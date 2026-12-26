from __future__ import annotations

# Standard
import time
import socket
import ipaddress
from typing import Any
from urllib.parse import quote, urljoin, urlparse

# Libraries
import requests  # type: ignore
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter  # type: ignore
from urllib3.connection import HTTPConnection, HTTPSConnection
from urllib3.connectionpool import HTTPConnectionPool, HTTPSConnectionPool

# Modules
from .args import args


def check_public_address(address: str) -> None:
    """Raise if an IP address is not a public internet address."""
    ip = ipaddress.ip_address(address.split("%")[0])

    if not ip.is_global:
        raise ValueError("Local and private network addresses can't be read.")


def check_public_peer(conn: Any) -> None:
    """Raise, and drop the connection, if it ended up at a non-public address."""
    sock = conn.sock

    if sock is None:
        raise ValueError("The connection could not be verified.")

    try:
        check_public_address(str(sock.getpeername()[0]))
    except Exception:
        conn.close()
        raise


# Checking the host name before the request is not enough: the name is
# resolved again when connecting, and a hostile DNS server can answer with a
# public address the first time and a local one the second (DNS rebinding).
# These connections check the address they really connected to, before any
# request is sent through them.
class PublicHTTPConnection(HTTPConnection):
    def connect(self) -> None:
        super().connect()
        check_public_peer(self)


class PublicHTTPSConnection(HTTPSConnection):
    def connect(self) -> None:
        super().connect()
        check_public_peer(self)


# Pyright finds urllib3's own connection classes incompatible with the
# protocols these attributes are declared with, so it is silenced here.
class PublicHTTPPool(HTTPConnectionPool):
    ConnectionCls = PublicHTTPConnection  # pyright: ignore[reportAssignmentType]


class PublicHTTPSPool(HTTPSConnectionPool):
    ConnectionCls = PublicHTTPSConnection  # pyright: ignore[reportAssignmentType]


class PublicAdapter(HTTPAdapter):  # type: ignore[misc]
    """Requests adapter whose direct connections refuse non-public addresses."""

    def init_poolmanager(self, *pool_args: Any, **pool_kwargs: Any) -> None:
        super().init_poolmanager(*pool_args, **pool_kwargs)

        self.poolmanager.pool_classes_by_scheme = {
            "http": PublicHTTPPool,
            "https": PublicHTTPSPool,
        }


class Search:
    def __init__(self) -> None:
        self.max_redirects = 5
        self.max_read_bytes = 5 * 1024 * 1024
        self.max_read_seconds = 60

    def web_search(self, query: str) -> str:
        # 0. Try 4get if instances are registered
        if args.fourget_instances:
            for instance in args.fourget_instances:
                result = self.search_4get(instance, query)

                if result:
                    return result

        # 1. Try DuckDuckGo Instant Answer API (fast, structured)
        try:
            ddg_api_result = self.duckduckgo_api_search(query)

            if ddg_api_result:
                return ddg_api_result
        except Exception:
            pass

        # 2. Try DuckDuckGo HTML Scrape
        try:
            ddg_html_result = self.duckduckgo_html_search(query)

            if ddg_html_result:
                return ddg_html_result
        except Exception:
            pass

        # 3. Try Google Scrape (Final Fallback)
        try:
            return self.google_scrape_search(query)
        except Exception as e:
            return f"Error performing web search: {e}"

    def duckduckgo_api_search(self, query: str) -> str:
        try:
            # DuckDuckGo instant answer API
            ddg_url = "https://api.duckduckgo.com/"

            params = {
                "q": query,
                "format": "json",
                "no_redirect": "1",
                "no_html": "1",
                "skip_disambig": "1",
            }

            response = requests.get(ddg_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            result_parts = []

            # Check for instant answer
            if data.get("AbstractText"):
                result_parts.append(f"Summary: {data['AbstractText']}")

                if data.get("AbstractURL"):
                    result_parts.append(f"Source: {data['AbstractURL']}")

            # Check for definition
            if data.get("Definition"):
                result_parts.append(f"Definition: {data['Definition']}")

                if data.get("DefinitionURL"):
                    result_parts.append(f"Source: {data['DefinitionURL']}")

            # Check for answer (direct answer from API)
            if data.get("Answer"):
                result_parts.append(f"Direct Answer: {data['Answer']}")

                if data.get("AnswerType"):
                    result_parts.append(f"Answer Type: {data['AnswerType']}")

            # Check for related topics with more details
            if data.get("RelatedTopics") and (len(data["RelatedTopics"]) > 0):
                result_parts.append("\nRelated information:")

                for i, topic in enumerate(data["RelatedTopics"][:5], 1):
                    if not isinstance(topic, dict):
                        continue

                    if topic.get("Text"):
                        result_parts.append(f"{i}. {topic['Text']}")

                        if topic.get("FirstURL"):
                            result_parts.append(f"   URL: {topic['FirstURL']}")
                    elif "Topics" in topic:
                        # Grouped topics have no text of their own
                        for j, subtopic in enumerate(topic["Topics"][:3]):
                            if isinstance(subtopic, dict) and subtopic.get("Text"):
                                result_parts.append(f"{i}.{j + 1}. {subtopic['Text']}")

                                if subtopic.get("FirstURL"):
                                    result_parts.append(
                                        f"       URL: {subtopic['FirstURL']}"
                                    )

            # Check for results (sometimes contains additional info)
            if data.get("Results") and len(data["Results"]) > 0:
                result_parts.append("\nSearch Results:")

                for i, result in enumerate(data["Results"][:3], 1):
                    if isinstance(result, dict):
                        if result.get("Text"):
                            result_parts.append(f"{i}. {result['Text']}")

                        if result.get("FirstURL"):
                            result_parts.append(f"   URL: {result['FirstURL']}")

            if result_parts:
                return f"Search results for '{query}':\n\n" + "\n".join(result_parts)

            return ""
        except Exception:
            return ""

    def duckduckgo_html_search(self, query: str) -> str:
        try:
            search_url = "https://html.duckduckgo.com/html/"

            params = {
                "q": query,
                "kl": "us-en",  # US English
            }

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }

            response = requests.get(
                search_url, params=params, headers=headers, timeout=10
            )

            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            results = []

            # Find result snippets in DuckDuckGo HTML
            result_divs = soup.find_all("div", class_="result__snippet")

            for div in result_divs[:5]:  # Get first 5 results
                text = div.get_text(strip=True)

                if (len(text) > 30) and (len(text) < 400):
                    results.append(text)

            # Also try to find result bodies if snippets aren't found
            if not results:
                result_bodies = soup.find_all("div", class_="result__body")

                for body in result_bodies[:5]:
                    text = body.get_text(strip=True, separator=" ")

                    # Clean up the text
                    sentences = text.split(".")
                    meaningful_sentences = []

                    for sntnce in sentences:
                        sentence = sntnce.strip()

                        if (20 < len(sentence) < 200) and (len(sentence.split()) > 3):
                            meaningful_sentences.append(sentence)

                    if meaningful_sentences:
                        clean_text = ". ".join(meaningful_sentences[:2]) + "."

                        if clean_text not in results:
                            results.append(clean_text)

            if results:
                formatted_results = f"DuckDuckGo search results for '{query}':\n\n"

                for i, result in enumerate(results, 1):
                    formatted_results += f"{i}. {result}\n\n"

                return formatted_results.strip()

            return ""
        except Exception:
            return ""  # Will trigger Google fallback

    def google_scrape_search(self, query: str) -> str:
        try:
            # Fallback to Google search
            search_url = "https://www.google.com/search"

            params = {
                "q": query,
                "num": 5,
                "hl": "en",
                "gl": "us",
            }

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",

                # No "br", requests can't decode brotli without an extra package
                "Accept-Encoding": "gzip, deflate",
                "DNT": "1",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1",
            }

            response = requests.get(
                search_url, params=params, headers=headers, timeout=10
            )

            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            extracted_info = []

            # Try to find knowledge panel information
            # Google uses various classes for knowledge panels and featured snippets
            knowledge_selectors = [
                "[data-attrid]",  # Knowledge panel attributes
                ".kno-rdesc",  # Knowledge panel description
                ".hgKElc",  # Featured snippet content
                ".IZ6rdc",  # Answer box content
                ".kp-blk",  # Knowledge panel block
                ".g-blk",  # General block
            ]

            for selector in knowledge_selectors:
                elements = soup.select(selector)

                for element in elements:
                    text = element.get_text(strip=True)

                    if (20 < len(text) < 300) and (text not in extracted_info):
                        extracted_info.append(text)

                    if len(extracted_info) >= 5:
                        break

                if len(extracted_info) >= 5:
                    break

            # If we found structured information, return it
            if extracted_info:
                result = f"Search results for '{query}':\n\n"

                for i, info in enumerate(extracted_info[:5], 1):
                    result += f"{i}. {info}\n\n"

                return result.strip()

            # Try to find regular search result snippets
            search_results = []

            # Look for search result containers
            result_containers = soup.select(".g, .tF2Cxc, .hlcw0c")

            for container in result_containers[:5]:
                # Try to find the snippet/description
                snippet_selectors = [".VwiC3b", ".s", ".st", "span"]
                snippet_text = ""

                for selector in snippet_selectors:
                    snippet_elem = container.select_one(selector)

                    if snippet_elem:
                        snippet_text = snippet_elem.get_text(strip=True)

                        if len(snippet_text) > 30:
                            break

                if snippet_text and (len(snippet_text) > 30):
                    search_results.append(snippet_text)

            if search_results:
                result = f'Web search results for "{query}":\n\n'

                for i, snippet in enumerate(search_results, 1):
                    result += f"{i}. {snippet}\n\n"

                return result.strip()

            # Final fallback - extract any meaningful text content
            # Remove navigation and footer elements first
            for elem in soup(["nav", "footer", "script", "style", "header"]):
                elem.decompose()

            # Get all text and look for relevant sentences
            all_text = soup.get_text(separator=" ", strip=True)
            sentences = all_text.split(".")
            relevant_sentences = []
            query_words = [word.lower() for word in query.split() if len(word) > 2]

            for sntnce in sentences:
                sentence = sntnce.strip()

                if 30 < len(sentence) < 300:
                    sentence_lower = sentence.lower()

                    # Check if sentence contains query terms
                    word_matches = sum(
                        1 for word in query_words if word in sentence_lower
                    )

                    if word_matches >= min(2, len(query_words)) and (
                        len(sentence.split()) > 5
                    ):
                        relevant_sentences.append(sentence)

                        if len(relevant_sentences) >= 5:
                            break

            if relevant_sentences:
                result = f"Web search found information about '{query}':\n\n"

                for i, sentence in enumerate(relevant_sentences[:5], 1):
                    result += f"{i}. {sentence}.\n\n"

                return result.strip()

            # Absolute final fallback
            return f"Search completed for '{query}' but no results could be extracted."
        except requests.exceptions.RequestException as e:
            return f"Error performing web search: Network error - {e}"
        except Exception as e:
            return f"Error performing web search: {e}"

    def check_public_url(self, url: str) -> None:
        """Raise if the URL is not plain http(s) or points into the local network."""
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Only http and https URLs can be read.")

        host = parsed.hostname

        if not host:
            raise ValueError("The URL has no host.")

        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)

        for info in infos:
            check_public_address(str(info[4][0]))

    def fetch_public_url(self, url: str, headers: dict[str, str]) -> str:
        """Download a page for the read_url tool, with network and size limits."""

        # URLs here are picked by the model, often from text found on the
        # web. A hostile page could ask it to read services that only this
        # machine or network can reach (localhost, routers, cloud metadata)
        # and then leak the result, so every hop is checked, redirects included.
        # The check here gives a clear error early, the adapter then verifies
        # the address each connection really reaches.
        with requests.Session() as session:
            session.mount("http://", PublicAdapter())
            session.mount("https://", PublicAdapter())
            deadline = time.monotonic() + self.max_read_seconds

            for _ in range(self.max_redirects + 1):
                self.check_public_url(url)

                response = session.get(
                    url, headers=headers, timeout=15, stream=True, allow_redirects=False
                )

                try:
                    location = response.headers.get("Location")

                    if response.is_redirect and location:
                        url = urljoin(url, location)
                        continue

                    response.raise_for_status()
                    chunks: list[bytes] = []
                    size = 0

                    # Stop early instead of pulling a huge file into memory
                    for chunk in response.iter_content(chunk_size=65536):
                        chunks.append(chunk)
                        size += len(chunk)

                        if size >= self.max_read_bytes:
                            break

                        # The timeout above is per read, so a server sending
                        # a few bytes at a time could hold the stream forever.
                        if time.monotonic() > deadline:
                            break

                    encoding = response.encoding or "utf-8"
                finally:
                    response.close()

                try:
                    return b"".join(chunks).decode(encoding, errors="replace")
                except LookupError:
                    return b"".join(chunks).decode("utf-8", errors="replace")

        raise ValueError("Too many redirects.")

    def read_url(self, url: str) -> str:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            }

            html = self.fetch_public_url(url, headers)
            soup = BeautifulSoup(html, "html.parser")

            for elem in soup(
                ["script", "style", "nav", "footer", "header", "noscript"]
            ):
                elem.decompose()

            # Newline separator keeps the block structure for the line split below
            text = soup.get_text(separator="\n", strip=True)
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = "\n".join(chunk for chunk in chunks if chunk)
            max_chars = 15000

            if len(text) > max_chars:
                text = text[:max_chars] + "\n\n... (content truncated)"

            return text
        except requests.exceptions.RequestException as e:
            return f"Error reading URL: Network error - {e}"
        except Exception as e:
            return f"Error reading URL: {e}"

    def search_wikipedia(self, query: str) -> str:
        """Search Wikipedia for factual information"""

        try:
            # Wikipedia API search - try direct page lookup first
            search_url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(
                query.replace(" ", "_"), safe=""
            )

            headers = {
                "User-Agent": "Meltdown/1.0 (https://github.com/Merkoba/meltdown)"
            }

            response = requests.get(search_url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()

                if data.get("extract") and not data.get("type") == "disambiguation":
                    result = f"Wikipedia information for '{query}':\n\n"
                    result += str(data["extract"])

                    if data.get("content_urls", {}).get("desktop", {}).get("page"):
                        result += (
                            f"\n\nSource: {data['content_urls']['desktop']['page']}"
                        )

                    return result

            # Try search API if direct lookup fails
            search_api_url = "https://en.wikipedia.org/w/api.php"

            params = {
                "action": "query",
                "format": "json",
                "list": "search",
                "srsearch": query,
                "srlimit": 3,  # Get top 3 results
            }

            response = requests.get(
                search_api_url, params=params, headers=headers, timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                search_results = data.get("query", {}).get("search", [])

                if search_results:
                    # Try to get the full summary for the best match
                    best_match = search_results[0]
                    page_title = best_match["title"]
                    page_slug = quote(page_title.replace(" ", "_"), safe="")

                    # Get the full page summary
                    summary_url = (
                        f"https://en.wikipedia.org/api/rest_v1/page/summary/{page_slug}"
                    )

                    summary_response = requests.get(
                        summary_url, headers=headers, timeout=10
                    )

                    if summary_response.status_code == 200:
                        summary_data = summary_response.json()

                        if summary_data.get("extract"):
                            result = f"Wikipedia information for '{query}':\n\n"
                            result += f"Article: {page_title}\n\n"
                            result += str(summary_data["extract"])

                            if (
                                summary_data.get("content_urls", {})
                                .get("desktop", {})
                                .get("page")
                            ):
                                result += f"\n\nSource: {summary_data['content_urls']['desktop']['page']}"

                            return result

                    # Fallback to snippet if summary fails
                    snippet = best_match.get("snippet", "")

                    if snippet:
                        # Clean HTML from snippet using BeautifulSoup
                        soup = BeautifulSoup(snippet, "html.parser")
                        clean_snippet = soup.get_text(strip=True)

                        if clean_snippet:
                            result = f"Wikipedia search result for '{query}':\n\n"
                            result += f"Article: {page_title}\n"
                            result += f"Summary: {clean_snippet}\n"
                            result += f"URL: https://en.wikipedia.org/wiki/{page_slug}"
                            return result

            return ""
        except Exception:
            return ""

    def search_4get(self, instance: str, query: str) -> str:
        try:
            url = f"{instance.rstrip('/')}/api/v1/web"
            params = {"s": query}

            headers = {
                "User-Agent": "Meltdown/1.0 (https://github.com/Merkoba/meltdown)"
            }

            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != "ok":
                return ""

            result_parts = []

            if data.get("answer"):
                for ans in data["answer"]:
                    if ans.get("title"):
                        result_parts.append(f"Answer: {ans['title']}")

                    if ans.get("description"):
                        result_parts.extend(
                            [
                                desc["value"]
                                for desc in ans["description"]
                                if desc.get("type") == "text" and desc.get("value")
                            ]
                        )

                    if ans.get("url"):
                        result_parts.append(f"Source: {ans['url']}")

            if data.get("web"):
                result_parts.append("\nSearch Results:")

                for i, res in enumerate(data["web"][:5], 1):
                    if res.get("title"):
                        result_parts.append(f"{i}. {res['title']}")

                    if res.get("description"):
                        result_parts.append(f"   {res['description']}")

                    if res.get("url"):
                        result_parts.append(f"   URL: {res['url']}")

            if result_parts:
                return (
                    f"4get search results for '{query}':\n\n"
                    + "\n".join(result_parts).strip()
                )

            return ""
        except Exception:
            return ""


search = Search()
