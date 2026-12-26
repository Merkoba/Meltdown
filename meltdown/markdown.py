from __future__ import annotations

# Standard
import re
from bisect import bisect_left
from typing import Any, ClassVar
from dataclasses import dataclass

# Modules
from .args import args
from .config import config
from .output import Output
from .utils import utils
from .widgets import widgets
from .shared import shared


@dataclass
class SnippetMatch:
    start_line: str
    end_line: str
    language: str
    line_num: int
    content: str = ""


@dataclass
class MatchItem:
    def __init__(self, line: int, items: list[re.Match[Any]]) -> None:
        self.line = line
        self.items = items


@dataclass
class IndexItem:
    def __init__(self, start: str, end: str, content: str, tag2: str = "") -> None:
        self.start = start
        self.end = end
        self.content = content
        self.tag2 = tag2


class Markdown:
    separator = "───────────────────"
    marker_indent_ordered = "\u200b\u200c\u200b"
    marker_indent_unordered = "\u200c\u200b\u200c"
    urls: ClassVar[dict[str, str]] = {}
    filelinks: ClassVar[dict[str, str]] = {}
    tablinks: ClassVar[dict[str, str]] = {}
    commandlinks: ClassVar[dict[str, str]] = {}
    scriptlinks: ClassVar[dict[str, str]] = {}
    promptlinks: ClassVar[dict[str, str]] = {}

    pattern_snippets: str
    pattern_bold_aster: str
    pattern_bold_under: str
    pattern_italic_aster: str
    pattern_italic_under: str
    pattern_highlight: str
    pattern_promptlink: str
    pattern_tablink: str
    pattern_filelink: str
    pattern_commandlink: str
    pattern_email: str
    pattern_quote: str
    pattern_url: str
    pattern_link: str
    pattern_scriptlink: str
    pattern_path: str
    pattern_header_1: str
    pattern_header_2: str
    pattern_header_3: str
    pattern_header_4: str
    pattern_header_5: str
    pattern_header_6: str
    pattern_separator: str
    pattern_table: str
    pattern_list_ordered: str
    pattern_list_unordered: str

    @staticmethod
    def tk_len(text: str) -> int:
        """Length of text measured in Tk text-widget index units."""
        return utils.tk_len(text)

    @staticmethod
    def build_patterns() -> None:
        protocols_list = ["https://", "http://", "www.", "ftp://", "sftp://", "ssh://"]
        protocols_string = Markdown.escape_chars(protocols_list, "|")
        protocols = rf"({protocols_string})"
        tick = utils.escape_regex("`")
        hash_ = utils.escape_regex("#")

        def get_u(c: str, n: int) -> str:
            return f"(?:{c}){{{n}}}"

        def get_t(c: str, n: int) -> str:
            u = get_u(c, n)
            return rf"(?:(?!{u}|\s).)"

        def get_t2(c: str, n: int) -> str:
            u = get_u(c, n)
            return rf"(?:(?!{u}).)"

        # *this thing* but not *this thing * and not math operations like 2*3
        # No spaces between the chars
        def char_regex_1(char: str, n: int = 1) -> str:
            c = utils.escape_regex(char)
            u = get_u(c, n)
            t = get_t(c, n)
            t2 = get_t2(c, n)

            if char == "*":
                # Special case for asterisk to avoid matching math operations
                return rf"(?P<all>(?<!\d){u}(?P<content>{t}{t2}*{t}|{t}){u}(?!\d))"

            # Original pattern for other characters
            return rf"(?P<all>{u}(?P<content>{t}{t2}*{t}|{t}){u})"

        # _this thing_ but not_this_thing
        # Chars have to be at the edges
        def char_regex_2(char: str, n: int = 1) -> str:
            c = utils.escape_regex(char)
            u = get_u(c, n)
            t = get_t(c, n)

            # The span length is capped: an open-ended ".*?" rescans the rest of
            # the line from every underscore, which takes many seconds (and
            # freezes the window) on a very long line with a lot of them.
            return rf"\b(?P<all>{u}(?P<content>{t}.{{0,1000}}?{t}|{t}){u})\b"

        # `this thing` or ` this thing `
        # There can be spaces between the chars
        def char_regex_3(char: str, n: int = 1) -> str:
            c = utils.escape_regex(char)
            u = get_u(c, n)
            t2 = get_t2(c, n)
            return rf"(?P<all>{u}(?P<content>{t2}+){u})"

        m_resp = utils.escape_regex(Output.marker_response)
        opt_m_resp = rf"(?:{m_resp})?" if m_resp else ""

        # Italic with one asterisk
        Markdown.pattern_italic_aster = char_regex_1("*")

        # Bold with two asterisks
        Markdown.pattern_bold_aster = char_regex_1("*", 2)

        # Italic with one underscore
        Markdown.pattern_italic_under = char_regex_2("_")

        # Bold with two underscores
        Markdown.pattern_bold_under = char_regex_2("_", 2)

        # Highlight with one backtick
        Markdown.pattern_highlight = char_regex_3("`")

        # Highlight with one double-quote
        Markdown.pattern_quote = char_regex_1('"')

        # Code snippets / fences
        # Capture stuff that could repeat BUT that has the slim
        # possibility of catastrophically backtracking in case
        # the stuff AFTER it fails to match (such as the closing
        # 3x backticks).
        # Allow a broader set of characters right after the opening fence so inline
        # snippets like ```:create-pier %qyt``` are matched. We treat that segment
        # as either a language (when followed by a newline) or as inline content
        # (when immediately followed by the closing fence). Restrict only backticks
        # and newlines here to avoid breaking fence detection.
        # Allow optional leading whitespace before closing backticks to support indented fences.
        Markdown.pattern_snippets = rf"^{opt_m_resp}[ \t]*(?P<fence>{tick}{{3,}})(?P<language>[^`\n]*)(?:\n|(?P=fence))(?=(?P<content>(?:(?![ \t]*(?P=fence))[^{tick}\n]+|\n|(?!^{opt_m_resp}[ \t]*(?P=fence)){tick}+)*))(?P=content)\s*(?:(?P=fence)|$)[ \t]*$"

        # Promptlink with special syntax args.promptlink + path + args.promptlink + content + args.promptlink
        pl = utils.escape_regex(args.promptlink)

        Markdown.pattern_promptlink = rf"(?:(?<=\s)|^)(?P<all>{pl}(?P<path>.+?){pl}(?P<content>.+?){pl})(?=[\s.,!?]|$)"

        # Tablink with special syntax args.tablink + id + args.tablink + content + args.tablink
        tl = utils.escape_regex(args.tablink)

        Markdown.pattern_tablink = rf"(?:(?<=\s)|^)(?P<all>{tl}(?P<path>.+?){tl}(?P<content>.+?){tl})(?=[\s.,!?]|$)"

        # Filelink with special syntax args.filelink + path + args.filelink + content + args.filelink
        fl = utils.escape_regex(args.filelink)

        Markdown.pattern_filelink = rf"(?:(?<=\s)|^)(?P<all>{fl}(?P<path>.+?){fl}(?P<content>.+?){fl})(?=[\s.,!?]|$)"

        # Commandlink with special syntax args.commandlink + path + args.commandlink + content + args.commandlink
        cl = utils.escape_regex(args.commandlink)

        Markdown.pattern_commandlink = rf"(?:(?<=\s)|^)(?P<all>{cl}(?P<path>.+?){cl}(?P<content>.+?){cl})(?=[\s.,!?]|$)"

        # URLs with http:// | https:// | ftp:// | www.
        Markdown.pattern_url = (
            rf"(?:(?<=\s)|^)(?P<all>(?P<content>({protocols})([^\s]+?)))(?=\s|$)"
        )

        # Scriptlink with special syntax args.scriptlink + path + args.scriptlink + content + args.scriptlink
        sl = utils.escape_regex(args.scriptlink)

        Markdown.pattern_scriptlink = rf"(?:(?<=\s)|^)(?P<all>{sl}(?P<path>.+?){sl}(?P<content>.+?){sl})(?=[\s.,!?]|$)"

        # Email
        Markdown.pattern_email = r"(?:(?<=\s)|^)(?P<all>(?P<content>[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+))(?=[\s.,!?]|$)"

        # Unix paths like /home/user/file.txt or ~/folder
        # Avoid matching single-segment chat-style commands like "/about" by
        # rejecting a lone alphabetical segment (e.g., /about, /help).
        # Real paths with multiple segments (e.g., /etc/hosts) or tilde paths
        # (~/folder) still match.
        # Stops at space or typical punctuation like commas, quotes, or dashes.
        p_any = r"[^\s\/—\"',;!?*<>|(){}\[\]]"
        p_end = r"[^\s\/—\"',;!?.*<>|(){}\[\]]"
        comp = rf"(?:{p_any}*{p_end})"
        lb = r"(?:[\s—\"',;!?*<>|().{}\[\]]|$)"
        branch1 = rf"~/{comp}(?:/{comp})*"
        branch2 = rf"/{comp}(?:/{comp})+"
        branch3 = rf"/(?![A-Za-z]+{lb}){comp}"
        Markdown.pattern_path = rf"(?:(?<=[\s(\[{{])|^)(?!\/[A-Za-z]{{1,4}}\/{lb})(?P<all>(?P<content>{branch1}|{branch2}|{branch3}))"

        # Header with one hash
        Markdown.pattern_header_1 = rf"^(?P<all>{hash_}{{1}}\s+(?P<content>.*))$"

        # Header with two hashes
        Markdown.pattern_header_2 = rf"^(?P<all>{hash_}{{2}}\s+(?P<content>.*))$"

        # Header with three hashes
        Markdown.pattern_header_3 = rf"^(?P<all>{hash_}{{3}}\s+(?P<content>.*))$"

        # Header with four hashes
        Markdown.pattern_header_4 = rf"^(?P<all>{hash_}{{4}}\s+(?P<content>.*))$"

        # Header with five hashes
        Markdown.pattern_header_5 = rf"^(?P<all>{hash_}{{5}}\s+(?P<content>.*))$"

        # Header with six hashes
        Markdown.pattern_header_6 = rf"^(?P<all>{hash_}{{6}}\s+(?P<content>.*))$"

        # Separator line
        Markdown.pattern_separator = r"^-{3,}$"

        # Table row
        Markdown.pattern_table = r"^(?P<all>(?P<content>[ \t]*\|.*\|[ \t]*))$"

        # Bullet list (ordered)
        Markdown.pattern_list_ordered = (
            r"(^|(?<=\n\n))[ \t]*\d+[.)] [^\n]+"
            r"(?:\n{1,2}(?:[ \t]*\d+[.)] [^\n]+|[ \t]*[*-] [^\n]+))*"
        )

        # Bullet list (unordered)
        Markdown.pattern_list_unordered = (
            r"(^|(?<=\n\n))[ \t]*[*-] [^\n]+"
            r"(?:\n{1,2}(?:[ \t]*[*-] [^\n]+|[ \t]*\d+[.)] [^\n]+))*"
        )

        # Word URL like [Click here](https://example.com)
        Markdown.pattern_link = (
            r"(?:^|\s)(?P<all>\[(?P<content>[^\]]+)\]\((?P<url>[^\)]+)\))(?:$|\s)"
        )

    @staticmethod
    def escape_chars(chars: list[str], separator: str = "") -> str:
        clean = [utils.escape_regex(c) for c in chars]
        return separator.join(clean)

    @staticmethod
    def get_url_id(url: str) -> str | None:
        for id_, value in Markdown.urls.items():
            if value == url:
                return id_

        return None

    @staticmethod
    def get_url(url_id: str) -> str | None:
        url_id = url_id.replace("link_", "")
        return Markdown.urls.get(url_id)

    @staticmethod
    def get_promptlink_id(path: str) -> str | None:
        for id_, value in Markdown.promptlinks.items():
            if value == path:
                return id_

        return None

    @staticmethod
    def get_promptlink_path(promptlink_id: str) -> str | None:
        promptlink_id = promptlink_id.replace("promptlink_", "")
        return Markdown.promptlinks.get(promptlink_id)

    @staticmethod
    def get_filelink_id(path: str) -> str | None:
        for id_, value in Markdown.filelinks.items():
            if value == path:
                return id_

        return None

    @staticmethod
    def get_filelink_path(filelink_id: str) -> str | None:
        filelink_id = filelink_id.replace("filelink_", "")
        return Markdown.filelinks.get(filelink_id)

    @staticmethod
    def get_tablink_id(tab_id_str: str) -> str | None:
        for id_, value in Markdown.tablinks.items():
            if value == tab_id_str:
                return id_

        return None

    @staticmethod
    def get_tablink_path(tablink_id: str) -> str | None:
        tablink_id = tablink_id.replace("tablink_", "")
        return Markdown.tablinks.get(tablink_id)

    @staticmethod
    def get_commandlink_id(path: str) -> str | None:
        for id_, value in Markdown.commandlinks.items():
            if value == path:
                return id_

        return None

    @staticmethod
    def get_commandlink_path(commandlink_id: str) -> str | None:
        commandlink_id = commandlink_id.replace("commandlink_", "")
        return Markdown.commandlinks.get(commandlink_id)

    @staticmethod
    def get_scriptlink_id(path: str) -> str | None:
        for id_, value in Markdown.scriptlinks.items():
            if value == path:
                return id_

        return None

    @staticmethod
    def get_scriptlink_path(scriptlink_id: str) -> str | None:
        scriptlink_id = scriptlink_id.replace("scriptlink_", "")
        return Markdown.scriptlinks.get(scriptlink_id)

    def __init__(self, widget: Output) -> None:
        self.widget = widget

        self.not_nobody = [
            "clean",
            "join",
            "ordered",
            "unordered",
        ]

    def get_ranges(self, force_all: bool = False) -> list[tuple[str, int, int]]:
        has_checked = bool(
            self.widget.checked_markers_user or self.widget.checked_markers_ai
        )

        if force_all:
            markers = self.widget.get_markers(True, append=False)
        else:
            markers = self.widget.get_markers()

        ranges: list[tuple[str, int, int]] = []

        if not markers:
            if force_all or not has_checked:
                ranges.append(("nobody", 1, self.last_line()))

            return ranges

        def add(who: str, start_ln: int, end_ln: int) -> None:
            if (not ranges) and (start_ln > 1):
                if force_all or not has_checked:
                    ranges.append(("nobody", 1, start_ln - 1))

            ranges.append((who, start_ln, end_ln))

        for i, item in enumerate(markers):
            who = item["who"]
            start_ln = item["line"]

            if i < (len(markers) - 1):
                end_ln = int(markers[i + 1]["line"] - 1)
            else:
                end_ln = self.last_line()

            add(who, start_ln, end_ln)

        return ranges

    def format_all(self) -> None:
        for who, start_ln, end_ln in reversed(self.get_ranges()):
            self.format_section(who, start_ln, end_ln)

        self.indent_lines()

    def format_last(self) -> None:
        start_ln = int(self.widget.index("end - 1l").split(".")[0])
        end_ln = self.last_line()

        for who, sec_start, sec_end in reversed(self.get_ranges(True)):
            if sec_end < start_ln or sec_start > end_ln:
                continue

            overlap_start = max(start_ln, sec_start)
            overlap_end = min(end_ln, sec_end)
            self.format_section(who, overlap_start, overlap_end)

        self.indent_lines()

    def format_lines(self, start_ln: int) -> None:
        end_ln = self.last_line()

        for who, sec_start, sec_end in reversed(self.get_ranges(True)):
            if sec_end < start_ln or sec_start > end_ln:
                continue

            overlap_start = max(start_ln, sec_start)
            overlap_end = min(end_ln, sec_end)
            self.format_section(who, overlap_start, overlap_end)

        self.indent_lines()

    def format_streaming(self, safe_end_ln: int) -> None:
        for who, start_ln, end_ln in reversed(self.get_ranges(True)):
            if who != "ai":
                continue

            capped_end = min(end_ln, safe_end_ln)

            if capped_end < start_ln:
                continue

            self.format_section(who, start_ln, capped_end)
            break

        self.indent_lines()

    def format(self) -> None:
        if args.markdown == "none":
            return

        for who, start_ln, end_ln in reversed(self.get_ranges()):
            if args.markdown != "both":
                if args.markdown == "user":
                    if who != "user":
                        continue
                elif args.markdown == "ai":
                    if who != "ai":
                        continue

            self.format_section(who, start_ln, end_ln)

        self.indent_lines()

    def enabled(self, who: str, what: str) -> bool:
        if who == "nobody":
            return what not in self.not_nobody

        name = f"markdown_{what}"

        if not hasattr(args, name):
            return True

        arg = getattr(args, name)

        if arg == "none":
            return False

        if arg == "both":
            return True

        if arg == "user":
            return who == "user"

        if arg == "ai":
            return who == "ai"

        return False

    def format_section(self, who: str, start_ln: int, end_ln: int) -> None:
        prompt_replaced = False

        if (who == "user") and args.prompt_snippets:
            lines_before = self.last_line()

            if self.replace_prompt(start_ln, end_ln, who):
                prompt_replaced = True
                end_ln += self.last_line() - lines_before

        think_replaced = False

        if self.enabled(who, "think"):
            lines_before = self.last_line()

            if self.replace_think(start_ln, end_ln, who):
                think_replaced = True
                end_ln += self.last_line() - lines_before

        if self.enabled(who, "roles"):
            lines_before = self.last_line()

            if self.replace_roles(start_ln, end_ln, who):
                end_ln += self.last_line() - lines_before

        if self.enabled(who, "clean"):
            lines_before = self.last_line()

            if self.clean_lines(start_ln, end_ln, who):
                end_ln += self.last_line() - lines_before

        if self.enabled(who, "join"):
            lines_before = self.last_line()

            if self.join_lines(start_ln, end_ln, who):
                end_ln += self.last_line() - lines_before

        enable_snippets = self.enabled(who, "snippets")

        if prompt_replaced or (think_replaced and args.thought_snippets):
            enable_snippets = True

        if enable_snippets:
            lines_before = self.last_line()
            snip_done, _ = self.format_snippets(start_ln, end_ln, who)

            if snip_done:
                end_ln += self.last_line() - lines_before

        # Lists

        if self.enabled(who, "ordered"):
            lines_before = self.last_line()

            if self.format_lists(start_ln, end_ln, who, "ordered"):
                end_ln += self.last_line() - lines_before

        if self.enabled(who, "unordered"):
            lines_before = self.last_line()

            if self.format_lists(start_ln, end_ln, who, "unordered"):
                end_ln += self.last_line() - lines_before

        # Bold (two chars)

        if self.enabled(who, "bold_asterisk"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_bold_aster, "bold")

        if self.enabled(who, "bold_underscore"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_bold_under, "bold")

        # Italic (one char)

        if self.enabled(who, "italic_asterisk"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_italic_aster, "italic"
            )

        if self.enabled(who, "italic_underscore"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_italic_under, "italic"
            )

        if self.enabled(who, "highlight"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_highlight, "highlight"
            )

        if self.enabled(who, "quote"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_quote, "quote", True)

        # This used to be parsed no matter what, so setting it to "none"
        # still left the model able to write clickable prompt links.
        if self.enabled(who, "promptlink"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_promptlink, "promptlink"
            )

        self.do_format(start_ln, end_ln, who, Markdown.pattern_tablink, "tablink")

        if self.enabled(who, "filelink"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_filelink, "filelink")

        if self.enabled(who, "commandlink"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_commandlink, "commandlink"
            )

        if self.enabled(who, "link"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_link, "link")

        if self.enabled(who, "scriptlink"):
            self.do_format(
                start_ln, end_ln, who, Markdown.pattern_scriptlink, "scriptlink"
            )

        if self.enabled(who, "email"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_email, "email")

        if self.enabled(who, "url"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_url, "url")

        if self.enabled(who, "path"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_path, "path")

        if self.enabled(who, "header"):
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_1, "header_1")
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_2, "header_2")
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_3, "header_3")
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_4, "header_4")
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_5, "header_5")
            self.do_format(start_ln, end_ln, who, Markdown.pattern_header_6, "header_6")

        if self.enabled(who, "separator"):
            self.format_separators(start_ln, end_ln, who)

        if self.enabled(who, "table"):
            lines_before = self.last_line()

            if self.format_tables(start_ln, end_ln, who):
                end_ln += self.last_line() - lines_before

        self.tag_response_markers(start_ln, end_ln)
        self.tag_thinking_markers(start_ln, end_ln)

    def highlight_text(self, text: str) -> None:
        if args.case_insensitive_highlights:
            flag = "(?i)"
        else:
            flag = ""

        if args.bound_highlights:
            bound = r"(?:\s|^|$)"
        else:
            bound = ""

        pattern = rf"{flag}(?P<all>{bound}(?P<content>{re.escape(text)}){bound})"
        start_ln = 1
        end_ln = self.last_line()

        self.do_format(
            start_ln, end_ln, "nobody", pattern, "highlight_2", no_replace=True
        )

    def do_format(
        self,
        start_ln: int,
        end_ln: int,
        who: str,
        pattern: str,
        tag: str,
        no_replace: bool = False,
    ) -> None:
        skip_highlighted = tag not in ("highlight", "highlight_2")
        matches: list[MatchItem] = []
        lines = self.get_lines(start_ln, end_ln, who)

        for i, line in enumerate(lines):
            if not line.strip():
                continue

            if len(line) > 10_000:
                continue

            match_ = MatchItem(start_ln + i, list(re.finditer(pattern, line)))

            if match_.items:
                matches.append(match_)

        for mtch in reversed(matches):
            items = mtch.items
            indices: list[IndexItem] = []
            searched: set[str] = set()
            found: set[tuple[str, str]] = set()

            for item in reversed(items):
                all_ = item.group("all")

                # The search below finds every place this exact text appears on
                # the line, so a second match with the same text has nothing
                # left to find. Searching again for each one froze the window
                # on a line repeating one token hundreds of times, which is
                # what a model stuck in a loop writes.
                if all_ in searched:
                    continue

                searched.add(all_)

                if no_replace:
                    content = all_
                else:
                    content = item.group("content")

                tag2 = ""

                if tag == "link":
                    url = item.group("url")
                    url_id = Markdown.get_url_id(url)

                    if not url_id:
                        url_id = f"url_{len(Markdown.urls)}"
                        Markdown.urls[url_id] = url

                    tag2 = f"{tag}_{url_id}"

                if tag == "filelink":
                    fpath = item.group("path")
                    f_id = Markdown.get_filelink_id(fpath)

                    if not f_id:
                        f_id = f"path_{len(Markdown.filelinks)}"
                        Markdown.filelinks[f_id] = fpath

                    tag2 = f"{tag}_{f_id}"

                if tag == "promptlink":
                    ppath = item.group("path")
                    p_id = Markdown.get_promptlink_id(ppath)

                    if not p_id:
                        p_id = f"path_{len(Markdown.promptlinks)}"
                        Markdown.promptlinks[p_id] = ppath

                    tag2 = f"{tag}_{p_id}"

                if tag == "tablink":
                    tpath = item.group("path")
                    t_id = Markdown.get_tablink_id(tpath)

                    if not t_id:
                        t_id = f"path_{len(Markdown.tablinks)}"
                        Markdown.tablinks[t_id] = tpath

                    tag2 = f"{tag}_{t_id}"

                if tag == "commandlink":
                    cpath = item.group("path")
                    c_id = Markdown.get_commandlink_id(cpath)

                    if not c_id:
                        c_id = f"path_{len(Markdown.commandlinks)}"
                        Markdown.commandlinks[c_id] = cpath

                    tag2 = f"{tag}_{c_id}"

                if tag == "scriptlink":
                    spath = item.group("path")
                    s_id = Markdown.get_scriptlink_id(spath)

                    if not s_id:
                        s_id = f"path_{len(Markdown.scriptlinks)}"
                        Markdown.scriptlinks[s_id] = spath

                    tag2 = f"{tag}_{s_id}"

                search_col = 0

                # Lines over 10000 characters are skipped above, so this bound
                # is never reached, it only guarantees the loop ends.
                for _ in range(10_000):
                    start = self.widget.search(
                        all_,
                        f"{mtch.line}.{search_col}",
                        stopindex=f"{mtch.line}.end",
                    )

                    if not start:
                        break

                    # Always move past this occurrence before the next search
                    search_col = int(start.split(".")[1]) + Markdown.tk_len(all_)

                    if (start, content) in found:
                        continue

                    if skip_highlighted and (
                        "highlight" in self.widget.tag_names(start)
                    ):
                        continue

                    end = self.widget.index(f"{start} + {len(all_)}c")

                    if not end:
                        break

                    found.add((start, content))
                    indices.append(IndexItem(start, end, content, tag2))

            sorted_indices = sorted(
                indices, key=lambda x: int(x.start.split(".")[1]), reverse=True
            )

            for index_item in sorted_indices:
                if no_replace or (
                    self.widget.get(index_item.start, index_item.end)
                    == index_item.content
                ):
                    self.widget.tag_add(tag, index_item.start, index_item.end)

                    if index_item.tag2:
                        self.widget.tag_add(
                            index_item.tag2, index_item.start, index_item.end
                        )

                    continue

                existing_tags = self.widget.tag_names(index_item.start)

                self.widget_delete(
                    "do_format",
                    index_item.start,
                    index_item.end,
                )

                self.widget_insert(
                    "do_format",
                    index_item.start,
                    index_item.content,
                )

                for extag in existing_tags:
                    if extag not in ["sel"]:
                        self.widget.tag_add(
                            extag,
                            index_item.start,
                            f"{index_item.start} + {len(index_item.content)}c",
                        )

                self.widget.tag_add(
                    tag,
                    index_item.start,
                    f"{index_item.start} + {len(index_item.content)}c",
                )

                if index_item.tag2:
                    self.widget.tag_add(
                        index_item.tag2,
                        index_item.start,
                        f"{index_item.start} + {len(index_item.content)}c",
                    )

    def format_snippets(self, start_ln: int, end_ln: int, who: str) -> tuple[bool, int]:
        from .snippet import Snippet

        clines = self.get_lines(start_ln, end_ln, who)
        ctext = "\n".join(clines)
        num_lines = end_ln - start_ln
        matches = []

        # Find all fence positions (both opening and closing)
        # We need to track complete fence blocks to properly detect nesting
        fence_ranges = []

        m_resp_raw = Output.marker_response
        m_resp_esc = re.escape(m_resp_raw) if m_resp_raw else ""
        opt_m = rf"(?:{m_resp_esc})?" if m_resp_esc else ""

        for fence_match in re.finditer(
            rf"^{opt_m}[ \t]*`{{3,}}", ctext, flags=re.MULTILINE
        ):
            fence_pos = fence_match.start()
            fence_ranges.append(fence_pos)

        def inside_outer_fence(match_start: int) -> bool:
            # Count how many fence opening positions come before this match
            idx = bisect_left(fence_ranges, match_start)

            # If there's an odd number of fence positions before this match,
            # then we're inside a fence pair (between opening and closing)
            return (idx % 2) == 1

        for match_ in re.finditer(
            Markdown.pattern_snippets, ctext, flags=re.MULTILINE | re.DOTALL
        ):
            if inside_outer_fence(match_.start(0)):
                continue

            language = match_.group("language")
            content = match_.group("content")
            fence = match_.group("fence")

            # Determine whether this is an inline fenced snippet like ```something here```
            # In that case, group(1) was mistakenly captured as the language; treat it as content.
            try:
                match_str = match_.group(0)
                ticks_start_rel = match_str.find(fence)
                open_ticks_end = match_.start(0) + ticks_start_rel + len(fence)

                # Next character after the "language" capture
                after_lang_idx = open_ticks_end + (len(language) if language else 0)
                next_char = ctext[after_lang_idx : after_lang_idx + 1]
                is_inline_snippet = next_char != "\n"
            except Exception:
                is_inline_snippet = False

            if is_inline_snippet:
                # Swap: group(1) is actually the inline content and no language is specified
                content = language or ""
                language = ""
            else:
                language = language.strip()

            full_match_start_idx = match_.start(0)
            full_match_end_idx = match_.end(0)

            # Determine the real start and end line numbers in the widget
            start_line_num_in_ctext = self.get_line_number(ctext, full_match_start_idx)
            real_start_line = start_ln + start_line_num_in_ctext

            end_line_num_in_ctext = self.get_line_number(ctext, full_match_end_idx)
            real_end_line = start_ln + end_line_num_in_ctext

            # Determine the character indices for deletion
            # For multi-line, we delete whole lines. For single-line, we use char indices.
            if real_start_line != real_end_line:
                # Multi-line block
                start_index = f"{real_start_line}.0"
                end_index = f"{real_end_line}.end"
            else:
                # Single-line block
                line_start_idx = ctext.rfind("\n", 0, full_match_start_idx) + 1

                start_char_index = Markdown.tk_len(
                    ctext[line_start_idx:full_match_start_idx]
                )

                line_start_idx = ctext.rfind("\n", 0, full_match_end_idx) + 1

                end_char_index = Markdown.tk_len(
                    ctext[line_start_idx:full_match_end_idx]
                )

                start_index = f"{real_start_line}.{start_char_index}"
                end_index = f"{real_end_line}.{end_char_index}"

            match = SnippetMatch(
                start_index, end_index, language, real_start_line, content
            )

            matches.append(match)

        for match in reversed(matches):
            # --- 1. SAFE START INDEX CALCULATION ---
            # Instead of trusting ctext indices, find the actual backticks in the widget line.
            # This protects "ai: " or other prefixes from being deleted.
            line_content = self.widget.get(
                f"{match.start_line.split('.')[0]}.0",
                f"{match.start_line.split('.')[0]}.end",
            )

            tick_match = re.search(r"`{3,}", line_content)
            tick_index = tick_match.start() if tick_match else -1

            if tick_index != -1:
                # Use the actual position of backticks in the widget
                actual_start_index = f"{match.start_line.split('.')[0]}.{Markdown.tk_len(line_content[:tick_index])}"
            else:
                # Fallback (unlikely)
                actual_start_index = match.start_line

            # --- 2. CHECK FOR INLINE CONTENT ---
            # Check if there is text before the backticks on this specific line
            text_before = line_content[:tick_index] if tick_index != -1 else ""

            if m_resp_raw and text_before.startswith(m_resp_raw):
                text_before = text_before[len(m_resp_raw) :]

            is_inline_start = bool(text_before.strip())

            # --- 3. CAPTURE TRAILING TEXT (Universal) ---
            end_line_num = int(match.end_line.split(".")[0])
            trailing_text = self.widget.get(match.end_line, f"{end_line_num}.end")

            if trailing_text:
                self.widget_delete("snippets", match.end_line, f"{end_line_num}.end")

            # --- 4. DELETE THE SNIPPET ---
            # Delete from the SAFE start index (after "ai: ") to the end of the block
            self.widget_delete("snippets", actual_start_index, match.end_line)

            # --- 5. INSERT WIDGET WITH PROPER SPACING ---
            insertion_line = match.line_num

            if is_inline_start:
                if insertion_line == start_ln:
                    self.widget_insert("snippets", f"{insertion_line}.end", "\n\n")
                    insertion_line += 2
                else:
                    self.widget_insert("snippets", f"{insertion_line}.end", "\n")
                    insertion_line += 1
            elif insertion_line == start_ln + 1:
                self.widget_insert("snippets", f"{insertion_line}.0", "\n")
                insertion_line += 1
            elif insertion_line > start_ln + 1:
                prev_line = self.widget.get(
                    f"{insertion_line - 1}.0", f"{insertion_line - 1}.end"
                )

                clean_prev = Output.remove_markers(prev_line)

                if clean_prev.strip():
                    self.widget_insert("snippets", f"{insertion_line}.0", "\n")
                    insertion_line += 1

            # Create and insert the snippet widget
            snippet = Snippet(self.widget, match.content, match.language)
            widgets.window(self.widget, insertion_line, snippet)
            self.widget.snippets.append(snippet)

            # Re-insert trailing text if any
            if trailing_text:
                self.widget_insert("snippets", f"{insertion_line + 1}.0", trailing_text)

            # Ensure exactly one visually empty line AFTER the widget
            after_idx = insertion_line + 1
            after_text = self.widget.get(f"{after_idx}.0", f"{after_idx}.end")
            clean_text = after_text

            for m in [
                Output.marker_user,
                Output.marker_ai,
                Output.marker_separator,
                Output.marker_thinking,
                Output.marker_response,
                Output.marker_prompt_end,
            ]:
                if m:
                    clean_text = clean_text.replace(m, "")

            elements = self.widget.dump(
                f"{after_idx}.0", f"{after_idx}.end", window=True
            )

            has_window = any(e[0] == "window" for e in elements)

            if (
                clean_text.strip()
                or has_window
                or (after_idx >= int(self.widget.index("end - 1c").split(".")[0]))
            ):
                self.widget_insert("snippets", f"{after_idx}.0", "\n")

        return len(matches) > 0, num_lines

    def format_lists(self, start_ln: int, end_ln: int, who: str, mode: str) -> bool:
        lines = self.get_lines(start_ln, end_ln, who)
        text = "\n".join(lines)
        matches = []

        if mode == "ordered":
            pattern = Markdown.pattern_list_ordered
        else:
            pattern = Markdown.pattern_list_unordered

        for match_ in re.finditer(pattern, text, flags=re.MULTILINE | re.DOTALL):
            content_start = match_.start(0)
            line_1 = self.get_line_number(text, content_start)
            start_line = f"{start_ln + line_1}.0"
            content_end = match_.end(0)
            line_2 = self.get_line_number(text, content_end)
            end_line = f"{start_ln + line_2}.0"
            matches.append((start_line, end_line, content_start, match_.group(0)))

        len_matches = len(matches)

        for start_line, end_line, content_start, mtch in reversed(matches):
            line_1 = text[:content_start].count("\n")
            base_idx = start_line

            if line_1 == 0 and who in ("user", "ai"):
                _, end_col = self.prompt_cols(start_ln)

                if end_col > 0:
                    base_idx = f"{start_ln}.{end_col}"

            first_line = mtch.split("\n")[0]
            leading_spaces = len(first_line) - len(first_line.lstrip())
            tk_offset = Markdown.tk_len(first_line[:leading_spaces])
            check_idx = f"{base_idx} + {tk_offset}c"
            existing_tags = self.widget.tag_names(check_idx)

            if any(t in self.widget.word_tags for t in existing_tags):
                len_matches -= 1
                continue

            line_2 = len(mtch.split("\n"))
            line_end = line_1 + line_2
            sliced = lines[line_1:line_end]
            sliced = [line.strip() for line in sliced]
            spacing_mode = getattr(args, f"{mode}_spacing")

            if spacing_mode == "never":
                spaced = False
            elif spacing_mode == "always":
                spaced = True
            else:
                spaced = not all(line.strip() for line in sliced)

            space_1 = ""

            if config.font_family == "monospace":
                space_2 = " "
            else:
                space_2 = "  "

            ord_char = args.ordered_char.rstrip()
            un_char = args.unordered_char.rstrip()
            items = []
            n = 1

            for line in sliced:
                if re.match(r"^\d+[.)]", line):
                    m_ord = re.match(r"^(\d+)[.)]", line)

                    if m_ord:
                        num = m_ord.group(1)
                    else:
                        num = n

                    left = f"{space_1}{num}{ord_char}{space_2}"
                    c_line = re.sub(r"^\d+[.)]\s*", "", line).strip()
                    items.append(f"{self.marker_indent_ordered}{left}{c_line}")
                    n += 1
                elif line.startswith(("*", "-")):
                    left = f"{space_1}{un_char}{space_2}"
                    c_line = re.sub(r"^[*-]\s*", "", line).strip()
                    items.append(f"{self.marker_indent_unordered}{left}{c_line}")

            if len(items) == 0:
                len_matches -= 1
                continue

            if spaced:
                txt = "\n\n".join(items)
            else:
                txt = "\n".join(items)

            content_below_raw = self.widget.get(
                f"{end_line} +1 lines linestart", f"{end_line} +1 lines lineend"
            )

            content_below = content_below_raw.strip()

            is_list_below = content_below_raw.startswith(
                (self.marker_indent_ordered, self.marker_indent_unordered)
            )

            is_inline = False
            end_col = 0

            if line_1 == 0 and who in ("user", "ai"):
                _, end_col = self.prompt_cols(start_ln)

                if end_col > 0:
                    is_inline = True

            if start_line.split(".")[0] == "1":
                content_above = ""
                is_list_above = False
            else:
                content_above_raw = self.widget.get(
                    f"{start_line} - 1 lines linestart",
                    f"{start_line} - 1 lines lineend",
                )

                content_above = content_above_raw.strip()

                is_list_above = content_above_raw.startswith(
                    (self.marker_indent_ordered, self.marker_indent_unordered)
                )

            if is_inline:
                txt = f"\n\n{txt}"
            elif content_above and (not is_list_above):
                txt = f"\n{txt}"

            if content_below and (not is_list_below):
                txt += "\n"

            delete_start = f"{start_line} linestart"
            insert_pos = start_line

            if is_inline:
                delete_start = f"{start_ln}.{end_col}"
                insert_pos = f"{start_ln}.{end_col}"

            self.widget_delete(
                "lists",
                delete_start,
                f"{end_line} lineend",
            )

            self.widget_insert(
                "lists",
                insert_pos,
                txt,
            )

        return len_matches > 0

    def format_separators(self, start_ln: int, end_ln: int, who: str) -> None:
        matches = []
        lines = self.get_lines(start_ln, end_ln, who)
        m_resp = Output.marker_response

        for i, line in enumerate(lines):
            is_resp = False
            check_line = line

            if m_resp and line.startswith(m_resp):
                check_line = line[len(m_resp) :]
                is_resp = True

            if re.match(Markdown.pattern_separator, check_line):
                matches.append((i, is_resp))

        for i, is_resp in reversed(matches):
            self.widget_delete(
                "separators",
                f"{start_ln + i}.0",
                f"{start_ln + i}.end",
            )

            insert_text = Markdown.separator

            if is_resp:
                insert_text = m_resp + Markdown.separator

            self.widget_insert(
                "separators",
                f"{start_ln + i}.0",
                insert_text,
            )

            self.widget.tag_add(
                "separator",
                f"{start_ln + i}.0",
                f"{start_ln + i}.0 + {len(insert_text)}c",
            )

    def format_tables(self, start_ln: int, end_ln: int, who: str) -> bool:
        lines = self.get_lines(start_ln, end_ln, who)
        text = "\n".join(lines)
        matches = []
        inner_row = r"^[ \t]*\|?[^\n|]+(?:\|[^\n|]+)+\|?[ \t]*$"
        sep_row = r"^[ \t]*\|?[ \t]*:?-+:?[ \t]*" r"(?:\|[ \t]*:?-+:?[ \t]*)+\|?[ \t]*$"

        full_table = (
            rf"(?:{inner_row}\n?)+(?:{sep_row}\n?)+"
            rf"(?:(?:{inner_row}|{sep_row})\n?)*"
        )

        just_rows = rf"(?:{inner_row}\n?)+"
        pattern = rf"(?P<full>{full_table})|(?P<rows>{just_rows})"

        for match_ in re.finditer(pattern, text, flags=re.MULTILINE):
            is_full = match_.group("full") is not None
            content_start = match_.start(0)
            line_1 = self.get_line_number(text, content_start)
            content_end = match_.end(0)

            line_2 = self.get_line_number(
                text, content_end - (1 if text[content_end - 1] == "\n" else 0)
            )

            matches.append(
                (start_ln + line_1, start_ln + line_2, match_.group(0), is_full)
            )

        if not matches:
            return False

        from .table import Table

        if not hasattr(self.widget, "original_tables"):
            self.widget.original_tables = {}

        if not hasattr(self.widget, "table_widgets"):
            self.widget.table_widgets = {}

        if not hasattr(self.widget, "table_counter"):
            self.widget.table_counter = 0

        for start_line_num, end_line_num, mtch, is_full in reversed(matches):
            start_line_content = self.widget.get(
                f"{start_line_num}.0", f"{start_line_num}.end"
            )

            pipe_idx = start_line_content.find("|")

            if pipe_idx != -1:
                tk_col = Markdown.tk_len(start_line_content[:pipe_idx])
                start_index = f"{start_line_num}.{tk_col}"
            else:
                start_index = f"{start_line_num}.0"

            end_index = f"{end_line_num}.end"
            tags = self.widget.tag_names(start_index)
            table_tag = None

            for tag in tags:
                if tag.startswith("table_id_"):
                    table_tag = tag
                    break

            if not table_tag:
                for i in range(1, 6):
                    line_to_check = start_line_num - i

                    if line_to_check < 1:
                        break

                    line_start = f"{line_to_check}.0"

                    tags_on_line = self.widget.tag_names(line_start)
                    found_tag = None

                    for tag in tags_on_line:
                        if tag.startswith("table_id_"):
                            found_tag = tag
                            break

                    if found_tag:
                        text_between = self.widget.get(
                            f"{line_to_check}.1", start_index
                        )

                        clean_between = Output.remove_markers(text_between)
                        clean_between = clean_between.replace(" ", "").replace("\t", "")

                        if clean_between in ("", "\n"):
                            table_tag = found_tag

                        break

            if not table_tag and not is_full:
                continue

            if table_tag and table_tag in self.widget.original_tables:
                original_mtch = self.widget.original_tables[table_tag]
                clean_mtch = mtch.strip()

                if clean_mtch:
                    original_mtch = original_mtch.rstrip() + "\n" + clean_mtch
                    self.widget.original_tables[table_tag] = original_mtch

                table_widget = self.widget.table_widgets.get(table_tag)

                if table_widget:
                    table_widget.update_content(original_mtch)
                    self.widget_delete("tables", start_index, f"{end_index} + 1c")
            else:
                original_mtch = mtch
                table_tag = f"table_id_{self.widget.table_counter}"
                self.widget.table_counter += 1
                self.widget.original_tables[table_tag] = original_mtch
                self.widget_delete("tables", start_index, end_index)
                table_widget = Table(self.widget, original_mtch)
                self.widget.table_widgets[table_tag] = table_widget
                text_before = start_line_content[:pipe_idx] if pipe_idx > 0 else ""
                m_resp_raw = Output.marker_response

                if m_resp_raw and text_before.startswith(m_resp_raw):
                    text_before = text_before[len(m_resp_raw) :]

                is_inline_start = bool(text_before.strip())
                insertion_line = start_line_num

                if is_inline_start:
                    if insertion_line == start_ln:
                        self.widget_insert("tables", f"{insertion_line}.end", "\n\n")
                        insertion_line += 2
                    else:
                        self.widget_insert("tables", f"{insertion_line}.end", "\n")
                        insertion_line += 1
                elif insertion_line == start_ln + 1:
                    self.widget_insert("tables", f"{insertion_line}.0", "\n")
                    insertion_line += 1
                elif insertion_line > start_ln + 1:
                    prev_line = self.widget.get(
                        f"{insertion_line - 1}.0", f"{insertion_line - 1}.end"
                    )

                    clean_prev = Output.remove_markers(prev_line)

                    if clean_prev.strip():
                        self.widget_insert("tables", f"{insertion_line}.0", "\n")
                        insertion_line += 1

                widgets.window(self.widget, insertion_line, table_widget)
                end_tag_index = f"{insertion_line}.0 + 1c"
                self.widget.tag_add("table", f"{insertion_line}.0", end_tag_index)
                self.widget.tag_add(table_tag, f"{insertion_line}.0", end_tag_index)

                # Ensure exactly one visually empty line AFTER the widget
                after_idx = insertion_line + 1
                after_text = self.widget.get(f"{after_idx}.0", f"{after_idx}.end")
                clean_text = Output.remove_markers(after_text)

                if clean_text.strip():
                    self.widget_insert("tables", f"{after_idx}.0", "\n")

        return True

    def get_lines(self, start_ln: int, end_ln: int, who: str) -> list[str]:
        text = self.widget.get(f"{start_ln}.0", f"{end_ln}.end")
        lines = text.split("\n")
        _, end_col = self.prompt_cols(start_ln)

        if who in ("user", "ai"):
            if end_col > 0:
                line = self.widget.get(
                    f"{start_ln}.{end_col}", f"{start_ln}.end"
                ).lstrip()

                lines[0] = line

        return lines

    def get_line_number(self, text: str, index: int) -> int:
        return text.count("\n", 0, index)

    def next_marker(self, start_ln: int) -> int:
        markers = self.widget.get_markers(True, append=False)

        for i, marker in enumerate(markers):
            if marker["line"] == start_ln:
                if i < len(markers) - 1:
                    return int(markers[i + 1]["line"] - 1)

        return self.last_line()

    def last_line(self) -> int:
        return int(self.widget.index("end").split(".")[0])

    def prompt_cols(self, start_ln: int) -> tuple[int, int]:
        end_marker = Output.marker_prompt_end

        start = self.widget.search(
            end_marker, f"{start_ln}.0", stopindex=f"{start_ln}.end"
        )

        if start:
            start_col = int(start.split(".")[1])
            return 0, start_col + Markdown.tk_len(end_marker)

        d = utils.delimiter()
        marker = Output.marker_space
        end = f"{marker}{d}{marker}"
        start = self.widget.search(end, f"{start_ln}.0", stopindex=f"{start_ln}.end")

        if not start:
            return 0, 0

        start_col = int(start.split(".")[1])
        end_col = start_col + Markdown.tk_len(end)
        return 0, end_col

    def insert_first(self, start_ln: int, end_ln: int, text: str) -> None:
        _, end_col = self.prompt_cols(start_ln)

        if end_col > 0:
            self.widget_delete(
                "first",
                f"{start_ln}.{end_col}",
                f"{end_ln}.end",
            )

            self.widget_insert(
                "first",
                f"{start_ln}.{end_col}",
                text,
            )
        else:
            self.widget_delete("first", f"{start_ln}.0", f"{end_ln}.end")
            self.widget_insert("first", f"{start_ln}.0", text)

    def indent_lines(self) -> None:
        lines = self.widget.get("1.0", "end").split("\n")

        def get_lns(marker: str) -> list[int]:
            return [i + 1 for i, line in enumerate(lines) if line.startswith(marker)]

        def add_tags(lns: list[int], name: str) -> None:
            for line in lns:
                ln = f"{line}.0"
                self.widget.tag_add(name, ln, f"{ln} lineend")

                try:
                    space = lines[line - 1].index(" ")
                    tk_space = Markdown.tk_len(lines[line - 1][:space])
                    ln = f"{line}.0"
                    ln_end = f"{line}.{tk_space}"
                    self.widget.tag_add("list", ln, ln_end)
                except BaseException:
                    pass

        or_lines = get_lns(Markdown.marker_indent_ordered)
        add_tags(or_lines, "indent_ordered")

        un_lines = get_lns(Markdown.marker_indent_unordered)
        add_tags(un_lines, "indent_unordered")

    def join_lines(self, start_ln: int, end_ln: int, who: str) -> bool:
        elements = self.widget.dump(f"{start_ln}.0", f"{end_ln}.end", window=True)
        has_window = any(e[0] == "window" for e in elements)

        if has_window:
            return False

        lines = self.get_lines(start_ln, end_ln, who)
        lines = [line.strip() for line in lines]
        joined_lines = []
        current: list[str] = []
        inside_snippets = False
        char = args.join_lines_char
        ticks = "```"

        def do_join() -> None:
            nonlocal current

            if current:
                cleaned = [line for line in current if line.strip()]
                joined = f" {char} ".join(cleaned) + "\n"
                joined_lines.append(joined)
                current = []

        def do_add() -> None:
            nonlocal current

            if current:
                current.append("")
                joined_lines.extend(current)
                current = []

        for line in lines:
            if line.startswith(ticks):
                inside_snippets = not inside_snippets

                if inside_snippets:
                    do_join()
                else:
                    current.append(line)
                    do_add()
                    continue

            current.append(line)

        if inside_snippets:
            do_add()
        else:
            do_join()

        text = "\n".join(joined_lines).rstrip()

        if text == "\n".join(lines).rstrip():
            return False

        self.insert_first(start_ln, end_ln, text)
        return True

    def clean_lines(self, start_ln: int, end_ln: int, who: str) -> bool:
        elements = self.widget.dump(f"{start_ln}.0", f"{end_ln}.end", window=True)
        has_window = any(e[0] == "window" for e in elements)

        if has_window:
            return False

        lines = self.get_lines(start_ln, end_ln, who)
        cleaned = [line.strip() for line in lines]
        text = "\n".join(cleaned)
        text = re.sub(r"\n{3,}", "\n\n", text)

        if text == "\n".join(lines):
            return False

        self.insert_first(start_ln, end_ln, text)
        return True

    def replace_prompt(self, start_ln: int, end_ln: int, who: str) -> bool:
        elements = self.widget.dump(f"{start_ln}.0", f"{end_ln}.end", window=True)
        has_window = any(e[0] == "window" for e in elements)

        if has_window:
            return False

        lines = self.get_lines(start_ln, end_ln, who)

        if (not lines) or (not any(line.strip() for line in lines)):
            return False

        real_lines = [line.strip() for line in lines if line.strip()]

        if len(real_lines) < args.prompt_snippets_lines:
            prompt_len = sum(len(line) for line in lines)

            if prompt_len < args.prompt_snippets_chars:
                return False

        max_backticks = 2

        for line in lines:
            for match in re.finditer(r"`+", line):
                max_backticks = max(max_backticks, len(match.group(0)))

        fence = "`" * max(3, max_backticks + 1)
        new_lines = ["", f"{fence}Prompt", *lines, fence]
        text = "\n".join(new_lines).rstrip()
        self.insert_first(start_ln, end_ln, text)
        return True

    def replace_think(self, start_ln: int, end_ln: int, who: str) -> bool:
        lines = self.get_lines(start_ln, end_ln, who)
        start = args.markdown_think_start
        end = args.markdown_think_end

        def clean_line(s: str) -> str:
            return (
                s.replace(Output.marker_prompt_end, "")
                .replace(Output.marker_ai, "")
                .replace(Output.marker_user, "")
                .strip()
            )

        blocks: list[tuple[int, int]] = []
        in_think = False
        start_idx = -1

        for i, line in enumerate(lines):
            cl = clean_line(line)

            if cl == shared.think_token_start:
                in_think = True
                start_idx = i
            elif (cl == shared.think_token_end) and in_think:
                blocks.append((start_idx, i))
                in_think = False

        if not blocks:
            return False

        replaced_any = False

        for i_start, i_end in reversed(blocks):
            block_lines = lines[i_start : i_end + 1]
            max_backticks = 2

            for line in block_lines:
                for match in re.finditer(r"`+", line):
                    max_backticks = max(max_backticks, len(match.group(0)))

            fence = "`" * max(3, max_backticks + 1)
            content_lines = block_lines[1:-1]
            has_content = any(line.strip() for line in content_lines)
            new_block_lines = []

            if args.thought_snippets:
                if has_content:
                    while content_lines and not content_lines[0].strip():
                        content_lines.pop(0)

                    while content_lines and not content_lines[-1].strip():
                        content_lines.pop()

                    new_block_lines = [f"{fence}Thoughts", *content_lines, fence]
            elif has_content:
                new_block_lines = [
                    f"{Output.marker_thinking}{start}",
                    *content_lines,
                    f"{Output.marker_response}{end}",
                ]

            blk_start_ln = start_ln + i_start
            blk_end_ln = start_ln + i_end

            if new_block_lines:
                block_text = "\n".join(new_block_lines)
                _, end_col = self.prompt_cols(blk_start_ln)

                if end_col > 0:
                    self.widget_delete(
                        "think",
                        f"{blk_start_ln}.{end_col}",
                        f"{blk_end_ln}.end",
                    )

                    self.widget_insert(
                        "think",
                        f"{blk_start_ln}.{end_col}",
                        block_text,
                    )
                else:
                    self.widget_delete(
                        "think",
                        f"{blk_start_ln}.0",
                        f"{blk_end_ln}.end",
                    )

                    self.widget_insert(
                        "think",
                        f"{blk_start_ln}.0",
                        block_text,
                    )

                replaced_any = True

        return replaced_any

    def replace_roles(self, start_ln: int, end_ln: int, who: str) -> bool:
        lines = self.get_lines(start_ln, end_ln, who)
        new_lines = []
        user_text = args.role_user_text
        assistant_text = args.role_assistant_text
        system_text = args.role_system_text
        changed = False

        for line in lines:
            if line.startswith(shared.role_user_token):
                new_lines.append(user_text)
                changed = True
            elif line.startswith(shared.role_assistant_token):
                new_lines.append(assistant_text)
                changed = True
            elif line.startswith(shared.role_system_token):
                new_lines.append(system_text)
                changed = True
            else:
                new_lines.append(line)

        if changed and new_lines:
            text = "\n".join(new_lines)
            self.insert_first(start_ln, end_ln, text)
            return True

        return False

    def widget_insert(self, where: str, *all_args: Any) -> None:
        self.widget.insert(*all_args)

    def widget_delete(self, where: str, *all_args: Any) -> None:
        self.widget.delete(*all_args)

    def tag_response_markers(self, start_ln: int, end_ln: int) -> None:
        m_resp = Output.marker_response
        pos = f"{start_ln}.0"
        end_index = f"{end_ln}.end"

        while True:
            pos = self.widget.search(m_resp, pos, stopindex=end_index)

            if not pos:
                break

            line_num = pos.split(".")[0]

            self.widget.tag_add(
                "response_delimiter",
                f"{line_num}.0",
                f"{line_num}.end",
            )

            pos = f"{line_num}.end + 1c"

    def tag_thinking_markers(self, start_ln: int, end_ln: int) -> None:
        m_think = Output.marker_thinking
        pos = f"{start_ln}.0"
        end_index = f"{end_ln}.end"

        while True:
            pos = self.widget.search(m_think, pos, stopindex=end_index)

            if not pos:
                break

            line_num = pos.split(".")[0]

            self.widget.tag_add(
                "thinking_delimeter",
                pos,
                f"{line_num}.end",
            )

            pos = f"{line_num}.end + 1c"


Markdown.build_patterns()
