from __future__ import annotations

# Standard
import os

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

import json
import threading
from pathlib import Path
from typing import Any
from collections.abc import Callable

# Libraries
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Models

# Modules
from .app import app
from .args import args
from .config import config
from .display import display
from .utils import utils
from .search import search
from .job import Job
from .autocomplete import autocomplete

ToolCallsBuffer = dict[str, dict[str, Any]]


class ToolHandler:
    def __init__(self, models: Models) -> None:
        self.models = models

    def setup_tools(self) -> None:
        self.search_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the internet for up-to-date or verifiable information if you need to. Use this when the user asks about recent events, news, current statistics, geography, or anything requiring fact-checking. Run only a small number of focused, high-value searches — avoid broad or repetitive query chains.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query to use. Be specific and keyword-focused. Prefer short, direct terms over full sentences, and target the most relevant keywords for the information needed.",
                            }
                        },
                        "required": ["query"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "read_url",
                    "description": "Read the text content of a specific URL. Use this to visit links found in web_search results to extract more detailed information.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "The URL to visit and read content from.",
                            }
                        },
                        "required": ["url"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "search_wikipedia",
                    "description": "Search Wikipedia for exact, factual information about entities, historical events, people, places, or concepts. Use this when you need reliable encyclopedia information.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The Wikipedia search query to use. Use direct names or concepts.",
                            }
                        },
                        "required": ["query"],
                    },
                },
            },
        ]

        self.image_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "generate_image",
                    "description": "Generate an image using the available image model based on a text prompt. Use this when the user explicitly asks to create, draw, or generate an image or picture. Your response MUST just be a simple done message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "prompt": {
                                "type": "string",
                                "description": "The detailed visual description of the image to generate.",
                            }
                        },
                        "required": ["prompt"],
                    },
                },
            },
        ]

        self.memory_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "memory_tool",
                    "description": "Manage a virtual /memories directory for persistent storage across conversations. Supports create, view, append, str_replace, and delete operations on text files.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "operation": {
                                "type": "string",
                                "enum": [
                                    "create",
                                    "view",
                                    "str_replace",
                                    "list",
                                    "append",
                                    "delete",
                                ],
                                "description": "The operation to perform: create (new file), view (read file), str_replace (edit file), list (show all files), append (add to end of file), delete (remove file)",
                            },
                            "file_path": {
                                "type": "string",
                                "description": "Path to the file in /memories directory (e.g., 'notes.txt', 'projects/todo.md')",
                            },
                            "content": {
                                "type": "string",
                                "description": "Content to write when creating a file",
                            },
                            "old_str": {
                                "type": "string",
                                "description": "String to replace when using str_replace operation",
                            },
                            "new_str": {
                                "type": "string",
                                "description": "Replacement string for str_replace operation",
                            },
                        },
                        "required": ["operation"],
                    },
                },
            },
        ]

        self.document_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "generate_document",
                    "description": "Create a document file (e.g., .md, .txt, .html, .csv) and save it in the temp directory. Prefer this over code snippets for large text, documents, or reports. Do not output the path of the file or the content of the document in your response, the function will handle it automatically. Your response MUST just be a simple done message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "The text content of the document to create.",
                            },
                            "extension": {
                                "type": "string",
                                "description": "The file extension without the dot (e.g., 'md', 'txt', 'html', 'csv').",
                            },
                        },
                        "required": ["content", "extension"],
                    },
                },
            },
        ]

        self.script_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "save_script",
                    "description": "Save a generated python script to the scripts directory. Do not output the path of the file or the content of the script in your response. Your response MUST just be a simple done message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "The complete python code of the script to save.",
                            }
                        },
                        "required": ["content"],
                    },
                },
            },
        ]

        self.clipboard_tool_def = [
            {
                "type": "function",
                "function": {
                    "name": "read_clipboard",
                    "description": "Read the text currently stored in the user's clipboard. Use this when the user requests that the needed data is in the clipboard.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "write_clipboard",
                    "description": "Write text to the user's clipboard. Use this when the user requests that the output be saved into the clipboard. Your response MUST just be a simple done message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to write to the clipboard.",
                            }
                        },
                        "required": ["text"],
                    },
                },
            },
        ]

        self.toolfuncs: dict[str, Callable[..., Any]] = {
            "web_search": self.web_search,
            "read_url": self.read_url,
            "search_wikipedia": self.search_wikipedia,
            "memory_tool": self.handle_memory_tool,
            "generate_image": self.tool_generate_image,
            "generate_document": self.tool_generate_document,
            "save_script": self.tool_save_script,
            "read_clipboard": self.tool_read_clipboard,
            "write_clipboard": self.tool_write_clipboard,
        }

    def get_enabled_tools(self, job: Job) -> list[dict[str, Any]]:
        """Return the tool definitions that should be offered for this job."""
        tools: list[dict[str, Any]] = []

        if config.search_tool == "yes":
            tools.extend(self.search_tool_def)

        if config.image_tool == "yes":
            tools.extend(self.image_tool_def)

        if config.memory_tool == "yes":
            tools.extend(self.memory_tool_def)

        if config.document_tool == "yes":
            tools.extend(self.document_tool_def)

        if config.clipboard_tool == "yes":
            tools.extend(self.clipboard_tool_def)

        tools.extend(job.custom_tools)
        return tools

    def get_enabled_tool_names(self, job: Job) -> set[str]:
        return {
            tool.get("function", {}).get("name", "")
            for tool in self.get_enabled_tools(job)
        }

    def handle_memory_tool(
        self,
        operation: str,
        file_path: str = "",
        content: str = "",
        old_str: str = "",
        new_str: str = "",
    ) -> dict[str, Any]:
        """Handle memory tool operations and return results"""
        try:
            if operation == "create":
                return self.memory_create_file(file_path, content)

            if operation == "view":
                return self.memory_view_file(file_path)

            if operation == "append":
                return self.memory_append_file(file_path, content)

            if operation == "str_replace":
                return self.memory_str_replace(file_path, old_str, new_str)

            if operation == "list":
                return self.memory_list_files()

            if operation == "delete":
                return self.memory_delete_file(file_path)

            return {"error": "Unknown memory operation"}
        except Exception as e:
            return {"error": f"Memory tool failed: {e}"}

    def memory_path(self, file_path: str) -> Path | None:
        from .paths import paths

        base_path = paths.memories.resolve()

        # Models often pass paths like "/memories/notes.txt" (as the tool
        # description suggests); joining an absolute path would discard the
        # base dir, so strip the virtual prefix and leading slashes first.
        clean_path = file_path.strip().removeprefix("/memories/").lstrip("/")
        full_path = (base_path / clean_path).resolve()

        # Refuse the memories root itself, it's not a file.
        if full_path == base_path:
            return None

        try:
            full_path.relative_to(base_path)
        except ValueError:
            return None

        return full_path

    def memory_create_file(self, file_path: str, content: str) -> dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required for create operation"}

        full_path = self.memory_path(file_path)

        if full_path is None:
            return {"error": "Access denied: Cannot access files outside /memories"}

        if full_path.exists() and not full_path.is_file():
            return {"error": f"Not a file: /memories/{file_path}"}

        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")
        return {"success": f"Created file: /memories/{file_path}", "content": content}

    def memory_list_files(self) -> dict[str, Any]:
        from .paths import paths

        files = []

        for file_path in paths.memories.rglob("*"):
            if file_path.is_file() and not file_path.is_symlink():
                relative_path = file_path.relative_to(paths.memories)

                files.append(
                    {
                        "path": str(relative_path),
                        "size": file_path.stat().st_size,
                    }
                )

        return {"success": f"Found {len(files)} files", "files": files}

    def memory_view_file(self, file_path: str) -> dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required for view operation"}

        full_path = self.memory_path(file_path)

        if full_path is None:
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.is_file():
            return {"error": f"File not found: /memories/{file_path}"}

        content = full_path.read_text(encoding="utf-8", errors="replace")
        return {"success": f"Read file: /memories/{file_path}", "content": content}

    def memory_append_file(self, file_path: str, content: str) -> dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required for append operation"}

        if not content:
            return {"error": "content is required for append operation"}

        full_path = self.memory_path(file_path)

        if full_path is None:
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.is_file():
            return {"error": f"File not found: /memories/{file_path}"}

        with full_path.open("a", encoding="utf-8") as f:
            f.write(content)

        return {
            "success": f"Appended to file: /memories/{file_path}",
            "content": content,
        }

    def memory_str_replace(
        self, file_path: str, old_str: str, new_str: str
    ) -> dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required for str_replace operation"}

        if not old_str:
            return {"error": "old_str is required for str_replace operation"}

        full_path = self.memory_path(file_path)

        if full_path is None:
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.is_file():
            return {"error": f"File not found: /memories/{file_path}"}

        content = full_path.read_text(encoding="utf-8")

        if old_str not in content:
            return {"error": f"String not found in file: '{old_str}'"}

        new_content = content.replace(old_str, new_str)
        full_path.write_text(new_content, encoding="utf-8")

        return {
            "success": f"Replaced string in: /memories/{file_path}",
            "old_str": old_str,
            "new_str": new_str,
            "updated_content": new_content,
        }

    def memory_delete_file(self, file_path: str) -> dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required for delete operation"}

        full_path = self.memory_path(file_path)

        if full_path is None:
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.is_file():
            return {"error": f"File not found: /memories/{file_path}"}

        try:
            full_path.unlink()
            return {"success": f"Deleted file: /memories/{file_path}"}
        except Exception as e:
            return {"error": f"Failed to delete file: {e}"}

    def search_wikipedia(self, query: str) -> str:
        try:
            return search.search_wikipedia(query)
        except Exception as e:
            error_msg = f"Error performing Wikipedia search: {e}"
            utils.error(error_msg)
            return error_msg

    def read_url(self, url: str) -> str:
        try:
            return search.read_url(url)
        except Exception as e:
            error_msg = f"Error reading URL: {e}"
            utils.error(error_msg)
            return error_msg

    def web_search(self, query: str) -> str:
        try:
            return search.web_search(query)
        except Exception as e:
            error_msg = f"Error performing web search: {e}"
            utils.error(error_msg)
            return error_msg

    def parse_tool_arguments(self, raw_args: Any) -> Any:
        if isinstance(raw_args, dict):
            return raw_args

        if isinstance(raw_args, str):
            raw_str = raw_args.strip()

            if not raw_str:
                return {}

            try:
                return json.loads(raw_str)
            except Exception:
                return {}

        return {}

    def describe_memory_operation(self, args: dict[str, Any]) -> str:
        op = str(args.get("operation", "")).strip().lower()
        file_path = str(args.get("file_path", "")).strip()

        if op == "list":
            return "Memory: listing files"

        if op == "create":
            return f"Memory: creating {file_path}"

        if op == "view":
            return f"Memory: reading {file_path}"

        if op == "append":
            return f"Memory: appending to {file_path}"

        if op == "str_replace":
            return f"Memory: editing {file_path}"

        if op == "delete":
            return f"Memory: deleting {file_path}"

        if op:
            return f"Memory: running '{op}' on {file_path}"

        return "Using Memory tool"

    def describe_tool_details(self, name: str, args: dict[str, Any]) -> str:
        if not name:
            return ""

        if name == "memory_tool":
            return self.describe_memory_operation(args)

        if name == "web_search":
            query = str(args.get("query", "")).strip()

            if query:
                return f'Using Search tool: searching for "{query}"'

            return "Using Search tool: running a web query"

        if name == "read_url":
            url = str(args.get("url", "")).strip()

            if url:
                return f'Using Search tool: visiting "{url}"'

            return "Using Search tool: reading a URL"

        pretty_name = name.replace("_", " ").title()
        return f"Using {pretty_name} tool"

    def format_tool_descriptions(self, descriptions: list[str]) -> str:
        if not descriptions:
            return "Using tools..."

        if len(descriptions) == 1:
            return descriptions[0]

        return "; ".join(descriptions)

    def describe_tool_calls_from_buffer(
        self, tool_calls_buffer: ToolCallsBuffer
    ) -> str:
        descriptions = []

        for tool_call_data in tool_calls_buffer.values():
            function_block = tool_call_data.get("function", {})
            name = function_block.get("name", "")
            args_str = function_block.get("arguments", "")
            args = self.parse_tool_arguments(args_str)
            desc = self.describe_tool_details(name, args)

            if desc:
                descriptions.append(desc)

        return self.format_tool_descriptions(descriptions)

    def describe_tool_calls_from_message(self, tool_calls: list[Any]) -> str:
        descriptions = []

        for tool_call in tool_calls:
            fn = getattr(tool_call, "function", None)

            if not fn:
                continue

            name = getattr(fn, "name", "")
            raw_args = getattr(fn, "arguments", None)
            args = self.parse_tool_arguments(raw_args)
            desc = self.describe_tool_details(name, args)

            if desc:
                descriptions.append(desc)

        return self.format_tool_descriptions(descriptions)

    def tool_calls_to_buffer(
        self, tool_calls: list[Any], id_prefix: str = "call"
    ) -> ToolCallsBuffer:
        tool_calls_buffer: ToolCallsBuffer = {}

        for index, tool_call in enumerate(tool_calls):
            function = getattr(tool_call, "function", None)

            if not function:
                continue

            name = getattr(function, "name", "") or ""
            raw_args = getattr(function, "arguments", "") or ""

            if isinstance(raw_args, dict):
                arguments = json.dumps(raw_args)
            else:
                arguments = str(raw_args)

            tool_call_id = getattr(tool_call, "id", "") or f"{id_prefix}_{index}"

            tool_calls_buffer[str(index)] = {
                "id": tool_call_id,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": arguments,
                },
            }

        return tool_calls_buffer

    def remove_tools_from_gen_config(
        self, gen_config: dict[str, Any], names: set[str]
    ) -> None:
        if "tools" not in gen_config:
            return

        gen_config["tools"] = [
            tool
            for tool in gen_config["tools"]
            if tool.get("function", {}).get("name") not in names
        ]

        if not gen_config["tools"]:
            gen_config.pop("tools", None)
            gen_config.pop("tool_choice", None)

    def execute_tool_call(
        self,
        job: Job,
        name: str,
        arguments: str,
    ) -> str:
        custom_toolfuncs = job.custom_toolfuncs

        if name in custom_toolfuncs:
            toolfunc = custom_toolfuncs[name]

            if isinstance(toolfunc, str):
                env: dict[str, Any] = {}

                try:
                    exec(toolfunc, env)

                    if name in env:
                        toolfunc = env[name]
                    else:
                        funcs = [v for v in env.values() if callable(v)]

                        if funcs:
                            toolfunc = funcs[0]
                        else:
                            return f"Error: No function defined in custom toolfunc string for '{name}'."
                except Exception as e:
                    return f"Error compiling toolfunc '{name}': {e}"
        elif name in self.get_enabled_tool_names(job):
            toolfunc = self.toolfuncs.get(name)
        else:
            # Never run a built-in tool that wasn't offered to the model,
            # it could be requested through prompt injection.
            toolfunc = None

        if not toolfunc:
            return f"Error: Unknown tool '{name}'."

        execution_count = self.models.next_debug_count("tool_execution")

        self.models.debug_print(
            f"tool execute count={execution_count} tab={job.tab_id} "
            f"model={job.model} name={name} arguments_len={len(arguments)}"
        )

        try:
            tool_args = json.loads(arguments) if arguments else {}
        except json.JSONDecodeError as e:
            return f"Error: Invalid JSON arguments: {e}"

        if not isinstance(tool_args, dict):
            return "Error: Tool arguments must be a JSON object."

        try:
            if name == "generate_document":
                tool_args["tab_id"] = job.tab_id

            return str(toolfunc(**tool_args))
        except Exception as e:
            return f"Error executing function: {e}"

    def handle_tool_calls(
        self,
        tool_calls_buffer: ToolCallsBuffer,
        job: Job,
        messages: list[dict[str, Any]],
        stop_event: threading.Event,
        content: str = "",
        reasoning_content: str = "",
        iteration: int = 0,
        first_content: bool = False,
        is_nested: bool = False,
        clear_on_first_token: bool = False,
    ) -> tuple[str, set[str], bool]:
        from litellm import completion

        tab_id = job.tab_id
        model = job.model
        response_models: set[str] = set()

        try:
            tool_calls: list[dict[str, Any]] = []
            tool_messages: list[dict[str, Any]] = []

            if iteration >= args.max_tool_iterations:
                return (
                    f"\n\n(Reached maximum tool iterations ({args.max_tool_iterations}) without a final answer.)",
                    response_models,
                    False,
                )

            for index, tool_call_data in enumerate(tool_calls_buffer.values()):
                if stop_event.is_set():
                    break

                if not tool_call_data["function"]["name"]:
                    continue

                fn_name = tool_call_data["function"]["name"]
                fn_args_str = tool_call_data["function"]["arguments"]
                tool_call_id = tool_call_data["id"] or f"call_{index}"

                tool_calls.append(
                    {
                        "id": tool_call_id,
                        "type": "function",
                        "function": {"name": fn_name, "arguments": fn_args_str},
                    }
                )

                tool_messages.append(
                    {
                        "tool_call_id": tool_call_id,
                        "role": "tool",
                        "name": fn_name,
                        "content": self.models.execute_tool_call(
                            job,
                            fn_name,
                            fn_args_str,
                        ),
                    }
                )

            if stop_event.is_set():
                return "", response_models, False

            if not tool_messages:
                return "", response_models, False

            if len(tool_calls) == 1:
                name = tool_calls[0]["function"]["name"]

                # Don't feed image base64 back into the LLM context
                # Just return the image markdown directly to be rendered
                if name == "generate_image":
                    if args.link_images:
                        return str(tool_messages[0]["content"]), response_models, False

                    return app.lang("image_created"), response_models, False

            messages = list(messages)
            user_content = self.models.last_user_message(messages)
            ast_msg: dict[str, Any] = {"role": "assistant", "tool_calls": tool_calls}

            if content:
                ast_msg["content"] = content

            if reasoning_content:
                ast_msg["reasoning_content"] = reasoning_content

            messages.append(ast_msg)
            messages.extend(tool_messages)
            original_question = user_content if user_content else "the user's question"

            # Determine follow-up prompt based on tools used
            search_tool_names = {"web_search", "read_url", "search_wikipedia"}
            tool_names = {tc["function"]["name"] for tc in tool_calls}
            has_write_clipboard = "write_clipboard" in tool_names
            has_save_script = "save_script" in tool_names
            has_generate_document = "generate_document" in tool_names
            has_search_tool = bool(tool_names & search_tool_names)
            has_search_context = has_search_tool

            if not has_search_context:
                for msg in messages:
                    msg_tool_calls = msg.get("tool_calls", [])

                    for msg_tool_call in msg_tool_calls:
                        msg_function = msg_tool_call.get("function", {})

                        if msg_function.get("name") in search_tool_names:
                            has_search_context = True
                            break

                    if has_search_context:
                        break

            if has_search_context and iteration >= args.search_limit_2:
                follow_up_prompt = (
                    f"Use the search and URL results already provided to answer this question now: "
                    f'"{original_question}"\n\nDo not use any more search tools. Provide the final answer '
                    f"with the most relevant details, dates, numbers, and context available from the results."
                )
            elif has_search_context and iteration >= args.search_limit_1:
                follow_up_prompt = (
                    f"Use the search results provided above to answer this question: "
                    f'"{original_question}"\n\nDo not run more web searches. If a specific result must be '
                    f"opened to verify a detail, you may visit a URL. Otherwise, provide the final answer "
                    f"with the relevant details, dates, numbers, and context from the results."
                )
            elif has_search_context:
                follow_up_prompt = (
                    f"Based on the web search results provided above, please provide a comprehensive and detailed "
                    f'answer to this question: "{original_question}"\n\nUse the specific information, facts, '
                    f"and details from the search results to give an accurate, informative, and up-to-date response. "
                    f"Include relevant details, dates, numbers, and context from the search results in your answer. "
                    f"If you need more information, you can perform another search or visit specific URLs. "
                    f"Otherwise, provide your final answer."
                )
            elif has_write_clipboard:
                follow_up_prompt = f'The clipboard has already been updated successfully. Do not call write_clipboard again. Now provide the final response to the user\'s request: "{original_question}".'
            elif has_save_script:
                s_msgs = [
                    tm
                    for tm in tool_messages
                    if tm["name"] == "save_script"
                    and "Script created successfully at: " in str(tm["content"])
                ]

                script_names = [
                    Path(
                        str(tm["content"])
                        .replace("Script created successfully at: ", "")
                        .strip()
                    ).stem
                    for tm in s_msgs
                ]

                names_str = (
                    ", ".join(script_names) if script_names else "the generated name"
                )

                follow_up_prompt = f'The script has already been saved successfully as {names_str}. Do not call save_script again. Now provide the final response to the user\'s request: "{original_question}". You MUST mention the command to run it exactly as: script:{names_str} (do NOT put a slash before it, and do not put it in a code block).'
            elif has_generate_document:
                follow_up_prompt = f'The document has already been created successfully. Do not call generate_document again. Now provide the final response to the user\'s request: "{original_question}".'
            else:
                follow_up_prompt = f'Here are the results from the tool execution. Please use them to answer the user\'s request: "{original_question}". If you need more information, you can use the tools again.'

            messages.append(
                {
                    "role": "user",
                    "content": follow_up_prompt,
                }
            )

            gen_config = self.models.get_gen_config(
                messages, model, tab_id=tab_id, job=job
            )

            if has_write_clipboard:
                self.remove_tools_from_gen_config(gen_config, {"write_clipboard"})

            if has_save_script:
                self.remove_tools_from_gen_config(gen_config, {"save_script"})

            if has_generate_document:
                self.remove_tools_from_gen_config(gen_config, {"generate_document"})

            if has_search_context:
                if iteration >= args.search_limit_2:
                    self.remove_tools_from_gen_config(
                        gen_config,
                        search_tool_names,
                    )

                    self.models.debug_print(
                        f"web search budget exhausted tab={tab_id} "
                        f"next_iteration={iteration + 1}; forcing final answer"
                    )
                elif iteration >= args.search_limit_1:
                    self.remove_tools_from_gen_config(gen_config, {"web_search"})

                    self.models.debug_print(
                        f"web search query budget exhausted tab={tab_id} "
                        f"next_iteration={iteration + 1}; keeping read_url available"
                    )

            gen_config["stream"] = True
            created_docs = []
            created_images = []
            created_scripts = []

            for tm in tool_messages:
                if (
                    tm["name"] == "generate_document"
                    and "Document created successfully at: " in str(tm["content"])
                ):
                    path = (
                        str(tm["content"])
                        .replace("Document created successfully at: ", "")
                        .strip()
                    )

                    created_docs.append(path)
                elif tm["name"] == "generate_image":
                    path = str(tm["content"]).strip()

                    if path and not path.startswith("Error"):
                        created_images.append(path)
                elif tm[
                    "name"
                ] == "save_script" and "Script created successfully at: " in str(
                    tm["content"]
                ):
                    path = (
                        str(tm["content"])
                        .replace("Script created successfully at: ", "")
                        .strip()
                    )

                    created_scripts.append(path)

            docs_text = ""
            images_text = ""
            scripts_text = ""

            if created_docs and args.link_documents:
                docs_text = "\n\n".join(
                    [f"{app.lang('detail_document')}: {p}" for p in created_docs]
                )

            if created_images and args.link_images:
                images_text = "\n\n".join(
                    [f"{app.lang('detail_image')}: {p}" for p in created_images]
                )

            if created_scripts:
                scripts_text = "\n\n".join([f"Script: {p}" for p in created_scripts])

            links_text = docs_text or images_text or scripts_text
            new_prompt = False
            new_prompt_text = ""

            if not first_content:
                if not is_nested:
                    new_prompt = True

                    if links_text:
                        clear_on_first_token = False
                    else:
                        new_prompt_text = args.thinking_text
                        clear_on_first_token = True
                elif clear_on_first_token and links_text:
                    new_prompt = True
                    clear_on_first_token = False

            # This runs in the stream thread, so UI changes go through
            # the Tk main loop to keep them ordered with queued inserts.
            def update_display() -> None:
                if new_prompt:
                    display.remove_last_ai(tab_id)

                    display.prompt(
                        "ai",
                        text=new_prompt_text,
                        tab_id=tab_id,
                        model=job.model,
                        to_bottom=job.scroll,
                    )

                for text in (docs_text, images_text, scripts_text):
                    if text:
                        display.insert(
                            text + "\n\n", tab_id=tab_id, to_bottom=job.scroll
                        )

            if not job.background:
                app.root.after(0, update_display)

            if stop_event.is_set():
                return "", response_models, False

            needs_space = (
                content
                and (not content[-1].isspace())
                and (not clear_on_first_token)
                and (not links_text)
            )

            if needs_space:
                app.root.after(
                    0,
                    lambda t=tab_id, s=job.scroll: display.insert(
                        " ", tab_id=t, to_bottom=s
                    ),
                )

            try:
                follow_up_count = self.models.next_debug_count("follow_up_stream")

                self.models.debug_print(
                    f"tool follow-up stream count={follow_up_count} "
                    f"tab={tab_id} model={model} iteration={iteration + 1} "
                    f"tool_messages={len(tool_messages)}"
                )

                response: Any = completion(**gen_config, timeout=args.stream_timeout)

                ans, _start_gen, response_models_nested, _output_tokens = (
                    self.models.stream_handler.process_stream(
                        response,
                        job,
                        stop_event,
                        messages,
                        iteration=iteration + 1,
                        is_nested=True,
                        clear_on_first_token=clear_on_first_token,
                    )
                )

                response_models.update(response_models_nested)

                if needs_space and ans:
                    ans = " " + ans

                if docs_text:
                    ans = f"{docs_text}\n\n{ans}" if ans else docs_text

                if images_text:
                    ans = f"{images_text}\n\n{ans}" if ans else images_text

                if scripts_text:
                    ans = f"{scripts_text}\n\n{ans}" if ans else scripts_text

                return ans, response_models, True
            except Exception as e:
                utils.error(e)

                return (
                    f"\n\nError getting follow-up response: {e}",
                    response_models,
                    False,
                )
        except Exception as e:
            utils.error(e)
            return f"\n\nError handling tool calls: {e}", response_models, False

    def tool_generate_image(self, prompt: str) -> str:
        import litellm

        litellm.suppress_debug_info = not args.debug_litellm

        try:
            model = self.models.get_litellm_model(args.image_model)

            response = litellm.image_generation(
                n=1,
                prompt=prompt,
                size=args.image_size,
                model=model,
                quality=args.image_quality,
            )

            if (not response) or (not response.data) or (not response.data[0]):
                return f"Error: No image generated ({model})."

            img_obj = response.data[0]
            b64_json = getattr(img_obj, "b64_json", None)
            img_url = getattr(img_obj, "url", None)

            if b64_json:
                return self.models.save_image(b64_json)

            if img_url:
                return self.models.save_image_url(img_url)

            return "Error: No image data found in response."
        except Exception as e:
            return f"Error generating image: {e}"

    def tool_save_script(self, content: str) -> str:
        from .paths import paths
        from .utils import utils
        from .scripts import scripts
        import time

        now = time.time()

        with self.models.lock:
            self.models.script_creation_timestamps = [
                t for t in self.models.script_creation_timestamps if now - t < 60
            ]

            if len(self.models.script_creation_timestamps) >= 100:
                return "Error: Script creation rate limit exceeded."

            self.models.script_creation_timestamps.append(now)

        paths.scripts.mkdir(parents=True, exist_ok=True)

        while True:
            name = utils.random_word()
            script_path = paths.scripts / f"{name}.py"
            autocomplete.register_word(name)

            if not script_path.exists():
                break

        script_path.write_text(content, encoding="utf-8")
        scripts.clear_detected_cache()
        return f"Script created successfully at: {script_path}"

    def tool_read_clipboard(self) -> str:
        result: dict[str, Any] = {"text": "", "error": None}
        event = threading.Event()

        def get() -> None:
            try:
                result["text"] = app.root.clipboard_get()
            except Exception as e:
                result["error"] = e

            event.set()

        app.root.after(0, get)
        event.wait(timeout=2.0)

        if result["error"]:
            utils.error(result["error"])
            return "Failed to read clipboard"

        return str(result["text"])

    def tool_write_clipboard(self, text: str) -> str:
        result: dict[str, Any] = {"error": None}
        event = threading.Event()

        def set_clipboard() -> None:
            try:
                app.root.clipboard_clear()
                app.root.clipboard_append(text)
            except Exception as e:
                result["error"] = e

            event.set()

        app.root.after(0, set_clipboard)
        event.wait(timeout=2.0)

        if result["error"]:
            utils.error(result["error"])
            return "Failed to write to clipboard"

        return "Done"

    def tool_generate_document(
        self, content: str, extension: str, tab_id: str = ""
    ) -> str:
        from .paths import paths

        try:
            now = time.time()
            ext = extension.strip().lstrip(".").lower()

            if (not ext) or (len(ext) > 10) or (not ext.isalnum()):
                return "Error: Invalid document extension."

            with self.models.lock:
                self.models.doc_creation_timestamps = [
                    t for t in self.models.doc_creation_timestamps if now - t < 60
                ]

                # Can only make 100 documents in 60 seconds
                if len(self.models.doc_creation_timestamps) >= 100:
                    return "Error: Document creation rate limit exceeded."

                self.models.doc_creation_timestamps.append(now)

            paths.documents.mkdir(parents=True, exist_ok=True)
            doc_path = paths.documents / f"gen_{time.time_ns()}.{ext}"
            doc_path.write_text(content, encoding="utf-8")
            return f"Document created successfully at: {doc_path}"
        except Exception as e:
            return f"Error creating document: {e}"
