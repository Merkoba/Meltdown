from __future__ import annotations

# Standard
import os

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

import io
import json
import base64
import threading
from pathlib import Path
from typing import Any, Callable

# Libraries
import time
import requests  # type: ignore
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from litellm.types.utils import ModelResponse
    from litellm.litellm_core_utils.streaming_handler import CustomStreamWrapper

# Modules
from .app import app
from .args import args
from .config import config
from .display import display
from .utils import utils
from .search import search
from .files import files as filesctrl
from .session import Item
from .variables import variables
from .filecontrol import filecontrol
from .modelcontrol import modelcontrol
from .system_prompt import system_prompt

PromptArg = dict[str, Any]
ToolCallsBuffer = dict[str, dict[str, Any]]


class Job:
    def __init__(
        self, tab_id: str, prompt: PromptArg, model: str = "", multiple: bool = False
    ) -> None:
        self.tab_id = tab_id
        self.prompt = prompt
        self.model = model
        self.is_image = False
        self.multiple = multiple

        if args.model_fallbacks and (not multiple):
            self.fallbacks = True
        else:
            self.fallbacks = False


class Models:
    def __init__(self) -> None:
        self.mode = None
        self.lock = threading.Lock()
        self.stop_events: dict[str, threading.Event] = {}
        self.stream_threads: dict[str, threading.Thread] = {}
        self.streaming_tabs: set[str] = set()
        self.stream_loading_tabs: set[str] = set()
        self.load_thread = threading.Thread()
        self.stream_date = 0.0
        self.last_response = ""
        self.icon_text = ""
        self.read_file_timeout = 10
        self.stop_stream_timeout = 5
        self.max_title_prompt = 1000

        kerr = "Use the model menu to set it."
        self.openai_key_error = f"Error: OpenAI API key not found. {kerr}"
        self.google_key_error = f"Error: Google API key not found. {kerr}"
        self.anthropic_key_error = f"Error: Anthropic API key not found. {kerr}"
        self.moonshot_key_error = f"Error: Kimi API key not found. {kerr}"
        self.openrouter_key_error = f"Error: OpenRouter API key not found. {kerr}"
        self.doc_creation_timestamps: list[float] = []

        self.gpts: list[tuple[str, str]] = [
            ("gpt-5.5", "GPT 5.5"),
            ("gpt-5.4", "GPT 5.4"),
            ("gpt-5.4-mini", "GPT 5.4 Mini"),
            ("gpt-4o", "GPT 4o"),
        ]

        self.geminis: list[tuple[str, str]] = [
            ("gemini-pro-latest", "Gemini Pro"),
            ("gemini-flash-latest", "Gemini Flash"),
        ]

        self.claudes: list[tuple[str, str]] = [
            ("claude-opus-4-7", "Claude 4 Opus"),
            ("claude-sonnet-4-6", "Claude Sonnet"),
            ("claude-haiku-4-5", "Claude Haiku"),
        ]

        self.kimis: list[tuple[str, str]] = [
            ("kimi-k2.6", "Kimi K2.6"),
            ("kimi-k2.5", "Kimi K2.5"),
            ("moonshot-v1-128k", "Moonshot 128K"),
            ("moonshot-v1-32k", "Moonshot 32K"),
            ("moonshot-v1-8k", "Moonshot 8K"),
        ]

        self.openrouters: list[tuple[str, str]] = [
            ("openrouter/openrouter/auto", "Auto"),
            ("openrouter/openrouter/owl-alpha", "Owl Alpha"),
            ("openrouter/nvidia/nemotron-3-super-120b-a12b", "Nemotron 3"),
            ("openrouter/openai/gpt-oss-120b", "GPT OSS"),
            ("openrouter/deepseek/deepseek-v4-flash", "DeepSeek Flash"),
            ("openrouter/google/gemma-4-31b-it", "Gemma 4"),
            ("openrouter/glm-4.5-air", "GLM 4.5"),
        ]

        self.openai_key = ""
        self.google_key = ""
        self.anthropic_key = ""
        self.moonshot_key = ""
        self.openrouter_key = ""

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
            "read_clipboard": self.tool_read_clipboard,
            "write_clipboard": self.tool_write_clipboard,
        }

    @property
    def streaming(self) -> bool:
        return len(self.streaming_tabs) > 0

    @property
    def stream_loading(self) -> bool:
        return len(self.stream_loading_tabs) > 0

    def setup(self) -> None:
        from .paths import paths

        # Memory Tool Configuration
        paths.memories.mkdir(parents=True, exist_ok=True)

    def model_is_gpt(self, name: str) -> bool:
        return name.startswith("gpt-")

    def model_is_gemini(self, name: str) -> bool:
        return name.startswith("gemini-")

    def model_is_claude(self, name: str) -> bool:
        return name.startswith("claude-")

    def model_is_kimi(self, name: str) -> bool:
        return name.startswith(("kimi-", "moonshot-"))

    def model_is_openrouter(self, name: str) -> bool:
        return name.startswith("openrouter/")

    def model_is_custom(self, name: str) -> bool:
        return name.startswith(("http://", "https://"))

    def clear_model(self) -> None:
        self.stream_date = 0.0

    def read_openai_key(self) -> None:
        from .paths import paths

        try:
            self.openai_key = filesctrl.read(paths.openai_key)
        except BaseException:
            self.openai_key = ""

    def read_google_key(self) -> None:
        from .paths import paths

        try:
            self.google_key = filesctrl.read(paths.google_key)
        except BaseException:
            self.google_key = ""

    def read_anthropic_key(self) -> None:
        from .paths import paths

        try:
            self.anthropic_key = filesctrl.read(paths.anthropic_key)
        except BaseException:
            self.anthropic_key = ""

    def read_moonshot_key(self) -> None:
        from .paths import paths

        try:
            self.moonshot_key = filesctrl.read(paths.moonshot_key)
        except BaseException:
            self.moonshot_key = ""

    def read_openrouter_key(self) -> None:
        from .paths import paths

        try:
            self.openrouter_key = filesctrl.read(paths.openrouter_key)
        except BaseException:
            self.openrouter_key = ""

    def get_custom_key(self, api_base: str) -> str:
        from .paths import paths

        safe_name = api_base.replace("://", "_").replace("/", "_").replace(":", "_")
        key_path = paths.custom_keys / f"{safe_name}.txt"

        if key_path.exists() and key_path.is_file():
            try:
                return filesctrl.read(key_path).strip()
            except Exception:
                pass

        return "dummy"

    def prompt_custom_key(self, api_base: str, job: Job) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            if not key:
                return

            paths.custom_keys.mkdir(parents=True, exist_ok=True)
            safe_name = api_base.replace("://", "_").replace("/", "_").replace(":", "_")
            key_path = paths.custom_keys / f"{safe_name}.txt"
            filesctrl.write(key_path, key)
            self.use_model(job)

        current_key = self.get_custom_key(api_base)

        if current_key == "dummy":
            current_key = ""

        Dialog.show_input(
            f"API Key for {api_base}",
            action,
            value=current_key,
            mode="password",
        )

    def stop_stream(self, tab_id: str | None = None, restarting: bool = False) -> None:
        if tab_id is None:
            tab_id = display.current_tab

        event = self.stop_events.get(tab_id)

        if event is not None:
            event.set()

        thread = self.stream_threads.get(tab_id)
        was_running = False

        if thread and thread.is_alive():
            was_running = True

            if args.model_feedback and (not args.quiet):
                display.print(app.lang("model_interrupted"))

            app.on_stop_requested()

        was_streaming = tab_id in self.streaming_tabs
        self.stop_events.pop(tab_id, None)
        self.stream_threads.pop(tab_id, None)
        self.streaming_tabs.discard(tab_id)

        if not restarting:
            if was_streaming or was_running:
                display.stream_ended(tab_id)
                app.on_stream_ended(tab_id)

    def stop_all_streams(self) -> None:
        for event in self.stop_events.values():
            event.set()

        if self.stream_threads and args.model_feedback and (not args.quiet):
            display.print(app.lang("model_interrupted"))
            app.on_stop_requested()

        for tab_id in list(self.streaming_tabs):
            display.stream_ended(tab_id)
            app.on_stream_ended(tab_id)

        self.streaming_tabs.clear()
        self.stop_events.clear()
        self.stream_threads.clear()

    def stream(self, prompt: PromptArg, tab_id: str | None = None) -> None:
        if not tab_id:
            tab_id = display.current_tab

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        if tabconvo.tab.mode == "ignore":
            return

        num_items = len(tabconvo.convo.items)

        if num_items >= args.max_items:
            display.print(
                app.lang("tab_limit"),
                tab_id=tab_id,
            )

            return

        model = prompt.get("model", "")
        all_models = self.get_models()

        if not all_models:
            return

        if model == "all":
            models = all_models
        elif isinstance(model, list):
            models = model
        elif model:
            models = [model]
        else:
            models = [all_models[0]]

        if not models:
            return

        config.model_changed_by_user = False

        if len(models) == 1:
            job = Job(tab_id, prompt, models[0], multiple=False)
            self.use_model(job)
        else:
            for model in models:
                new_tab_id = display.make_tab(no_intro=True)
                job = Job(new_tab_id, prompt.copy(), model, multiple=True)
                self.use_model(job)

    def get_api_keys(self, job: Job, model: str = "") -> bool:
        tab_id = job.tab_id

        if not model:
            model = job.model

        if not model:
            return False

        if self.model_is_gpt(model):
            self.read_openai_key()

            if not self.openai_key:
                display.print(self.openai_key_error, tab_id=tab_id)
                return False

            os.environ["OPENAI_API_KEY"] = self.openai_key
        elif self.model_is_gemini(model):
            self.read_google_key()

            if not self.google_key:
                display.print(self.google_key_error, tab_id=tab_id)
                return False

            os.environ["GOOGLE_API_KEY"] = self.google_key
        elif self.model_is_claude(model):
            self.read_anthropic_key()

            if not self.anthropic_key:
                display.print(self.anthropic_key_error, tab_id=tab_id)
                return False

            os.environ["ANTHROPIC_API_KEY"] = self.anthropic_key
        elif self.model_is_kimi(model):
            self.read_moonshot_key()

            if not self.moonshot_key:
                display.print(self.moonshot_key_error, tab_id=tab_id)
                return False

            os.environ["MOONSHOT_API_KEY"] = self.moonshot_key
        elif self.model_is_openrouter(model):
            self.read_openrouter_key()

            if not self.openrouter_key:
                display.print(self.openrouter_key_error, tab_id=tab_id)
                return False

            os.environ["OPENROUTER_API_KEY"] = self.openrouter_key
        elif self.model_is_custom(model):
            pass

        return True

    def use_model(self, job: Job) -> None:
        if not self.get_api_keys(job):
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        if args.image_model:
            self.get_api_keys(job, args.image_model)

        if job.fallbacks:
            for fb_model in self.get_models():
                if fb_model != job.model:
                    self.get_api_keys(job, fb_model)

        self.stop_stream(job.tab_id, restarting=True)
        prepared = self.prepare_stream(job)

        if not prepared:
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        stop_event = threading.Event()
        self.stop_events[job.tab_id] = stop_event

        def wrapper(
            job: Job,
            event: threading.Event,
            prep_data: tuple[list[dict[str, str]], Item],
        ) -> None:
            self.streaming_tabs.add(job.tab_id)
            app.root.after(0, app.do_checks)

            try:
                self.do_stream(job, event, prep_data)
            finally:

                def finalize(
                    t_id: str = job.tab_id, e: threading.Event = event
                ) -> None:
                    if self.stop_events.get(t_id) is e:
                        self.streaming_tabs.discard(t_id)
                        self.stream_threads.pop(t_id, None)
                        self.stop_events.pop(t_id, None)
                        display.stream_ended(t_id)
                        app.on_stream_ended(t_id)

                app.root.after(0, finalize)

        thread = threading.Thread(target=lambda: wrapper(job, stop_event, prepared))
        self.stream_threads[job.tab_id] = thread
        thread.daemon = True
        thread.start()

    def prepare_stream(
        self,
        job: Job,
    ) -> tuple[list[dict[str, str]], Item] | None:
        model = job.model

        if not model:
            return None

        prompt_text = job.prompt.get("text", "").strip()
        prompt_files = job.prompt.get("files", [])
        prompt_user = job.prompt.get("user", "").strip()
        no_history = job.prompt.get("no_history", False)
        history_cutoff = job.prompt.get("history_cutoff", -1)
        internal = job.prompt.get("internal", None)
        original_files = prompt_files
        tab_id = job.tab_id

        for pf in prompt_files:
            if utils.is_tab_page(pf):
                continue

            if (not utils.is_url(pf)) and (not Path(pf).exists()):
                display.print(f"{app.lang('file_not_found')}: {pf}")
                return None

        original_text = prompt_text

        if (not prompt_text) and (not prompt_files):
            return None

        if config.before:
            prompt_text = self.check_dot(config.before) + prompt_text

        if config.after:
            prompt_text = self.check_dot(prompt_text) + config.after

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return None

        if tabconvo.tab.mode == "ignore":
            return None

        log_dict: dict[str, Any] = {}
        log_dict["date"] = utils.now()
        log_dict["user"] = prompt_user if prompt_user else prompt_text
        log_dict["files"] = original_files
        log_dict["model"] = model
        log_dict["seed"] = config.seed
        log_dict["history"] = config.history
        log_dict["max_tokens"] = config.max_tokens
        log_dict["temperature"] = config.temperature
        log_dict["internal"] = internal

        # Temporary
        log_dict["ai"] = ""
        log_dict["duration"] = 0
        log_dict["tokens_per_second"] = 0

        messages: list[dict[str, Any]] = []

        if config.system:
            system = system_prompt.get_system(prompt_text)
            messages.append({"role": "system", "content": system})

        if config.memory_tool == "yes":
            try:
                memories = self.memory_list_files()

                memory_block = {
                    "role": "system",
                    "content": f"Current memory files status: {json.dumps(memories, indent=2)}",
                    "cache_control": {"type": "ephemeral"},
                }

                messages.append(memory_block)
            except Exception:
                pass

        history_items = []

        if tabconvo.convo.items and config.history and (not no_history):
            history_items = tabconvo.convo.items

        if history_items:
            if history_cutoff >= 0:
                history_items = history_items[:history_cutoff]

            for item in history_items[-abs(config.history) :]:
                user_value = getattr(item, "user", "")
                ai_value = getattr(item, "ai", "")

                if args.strip_thoughts:
                    ai_value = utils.strip_thoughts(ai_value)

                if (not user_value) or (not ai_value):
                    continue

                if self.long_url(user_value) or self.long_url(ai_value):
                    continue

                messages.append(
                    {"role": "user", "content": utils.replace_keywords(user_value)}
                )

                messages.append({"role": "assistant", "content": ai_value})

        prompt_text = utils.replace_keywords(prompt_text)

        if (not prompt_text) and (not prompt_files):
            return None

        tab_files = []
        image_files = []
        text_files = []

        for pf in prompt_files:
            is_tab = False
            is_image = False
            ext = Path(pf).suffix.lower()

            if utils.is_tab_page(pf):
                is_tab = True
            elif ext in [".png", ".jpg", ".jpeg", ".webp", ".gif"]:
                is_image = True
            elif utils.is_url(pf):
                if any(
                    pf.lower().endswith(e)
                    for e in [".png", ".jpg", ".jpeg", ".webp", ".gif"]
                ):
                    is_image = True

            if is_tab:
                tab_files.append(pf)
            elif is_image:
                image_files.append(pf)
            else:
                text_files.append(pf)

        combined_tab_text = ""

        for tbf in tab_files:
            ref_conv_id, ref_conv_mode = utils.extract_tab_page(tbf)

            if not ref_conv_id:
                continue

            from .session import session

            convo = session.get_conversation(ref_conv_id)

            if convo:
                tb_items = convo.items

                if tb_items:
                    if ref_conv_mode == "first":
                        tb_items = tb_items[:1]
                    elif ref_conv_mode == "last":
                        tb_items = tb_items[-1:]

                    combined_tab_text += "The following is a past conversation provided to you as context:\n\n"

                    for rfi in tb_items:
                        combined_tab_text += f"User: {rfi.user}\n\n"
                        combined_tab_text += f"AI: {rfi.ai}\n\n"

                    combined_tab_text += "--- End of conversation ---\n\n"

        if combined_tab_text:
            messages.append({"role": "user", "content": combined_tab_text.strip()})

        for tf in text_files:
            file_text = self.read_file(tf)

            if file_text:
                content = f"The following is a file: {tf}\n\n{file_text}\n\n--- End of file ---"
                messages.append({"role": "user", "content": content})

        ptext = prompt_text

        if internal:
            ptext = f"{internal}\n{ptext}"

        if image_files:
            content_items = []

            for img in image_files:
                if not utils.is_url(img):
                    converted = self.image_to_base64(img)

                    if not converted:
                        return None

                    img_url = converted
                else:
                    img_url = img

                content_items.append(
                    {"type": "image_url", "image_url": {"url": img_url}}
                )

            content_items.append({"type": "text", "text": ptext})
            messages.append({"role": "user", "content": content_items})
        else:
            messages.append({"role": "user", "content": ptext})

        o_text = prompt_user if prompt_user else original_text

        if not prompt_user:
            prompt_user = prompt_text

        display.prompt(
            "user",
            text=prompt_user,
            tab_id=tab_id,
            original=o_text,
            files=original_files,
            model=model,
        )

        display.prompt(
            "ai",
            text=args.thinking_text,
            tab_id=tab_id,
            model=model,
        )

        convo_item = tabconvo.convo.add(log_dict)
        display.stream_started(tab_id)
        return messages, convo_item

    def do_stream(
        self,
        job: Job,
        stop_event: threading.Event,
        prepared: tuple[list[dict[str, str]], Item],
    ) -> None:
        import litellm
        from litellm import completion
        from litellm.exceptions import AuthenticationError

        litellm.telemetry = False
        litellm.drop_params = True
        litellm.suppress_debug_info = not args.debug

        if args.debug:
            litellm._turn_on_debug()  # type: ignore

        if not prepared:
            return

        model = job.model
        tab_id = job.tab_id

        if not model:
            return

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        files = job.prompt.get("files", [])

        if files:
            for f in files:
                filesctrl.add_file(f)

            if args.clear_files_on_submit:
                filecontrol.clear()

        now = utils.now()
        messages, convo_item = prepared
        self.stream_loading_tabs.add(tab_id)

        if args.auto_title:
            if len(tabconvo.convo.items) == 1:
                if not tabconvo.tab.named:
                    threading.Thread(
                        target=lambda: self.generate_title(tab_id, job, model),
                        daemon=True,
                    ).start()

        models_to_try = [model]

        if job.fallbacks:
            models_to_try.extend(
                fb_model for fb_model in self.get_models() if fb_model != model
            )

        output: ModelResponse | CustomStreamWrapper | Any | None = None
        removed_tools = False
        ans = ""
        start_gen = 0.0
        response_models: set[str] = set()
        last_error: BaseException | None = None
        current_model = model

        for current_model in models_to_try:
            if stop_event.is_set():
                break

            job.model = current_model

            gen_config = self.get_gen_config(
                messages, current_model, tab_id=tab_id, prompt=job.prompt
            )

            removed_tools = False
            last_error = None

            try:
                output = completion(
                    **gen_config,
                    timeout=args.stream_timeout,
                )
            except AuthenticationError as e:
                last_error = e

                if current_model == models_to_try[-1]:
                    utils.error(e)

                continue
            except BaseException as e:
                last_error = e

                if "tools" in gen_config:
                    del gen_config["tools"]

                    if "tool_choice" in gen_config:
                        del gen_config["tool_choice"]

                    try:
                        output = completion(
                            **gen_config,
                            timeout=args.stream_timeout,
                        )

                        removed_tools = True
                    except BaseException as e2:
                        last_error = e2

                        if current_model == models_to_try[-1]:
                            utils.error(e2)

                        continue
                else:
                    if current_model == models_to_try[-1]:
                        utils.error(e)

                    continue

            if stop_event.is_set():
                break

            if not output:
                continue

            try:
                if config.stream == "yes":
                    ans, start_gen, response_models = self.process_stream(
                        output, job, stop_event
                    )
                else:
                    ans, start_gen, response_models = self.process_instant(
                        output, job, stop_event
                    )
            except BaseException as e:
                last_error = e

                if current_model == models_to_try[-1]:
                    utils.error(e)

                continue

            break

        self.stream_loading_tabs.discard(tab_id)

        if last_error and (not ans) and (not response_models):
            if isinstance(last_error, AuthenticationError):
                if self.model_is_custom(model):
                    api_base = self.get_gen_config(
                        messages, model, tab_id=tab_id, prompt=job.prompt
                    ).get("api_base", "")

                    app.root.after(0, lambda: self.prompt_custom_key(api_base, job))
                else:
                    app.root.after(0, lambda t=tab_id: display.remove_last_ai(t))  # type: ignore

                    app.root.after(
                        0,
                        lambda t=tab_id: display.print(  # type: ignore
                            app.lang("model_auth_error"), tab_id=t
                        ),
                    )
            else:
                app.root.after(
                    0,
                    lambda e=last_error, t=tab_id: display.print(  # type: ignore
                        f"Error: {e}",
                        tab_id=t,
                    ),
                )

            return

        if stop_event.is_set():  # <-- local event
            return

        res = self.clean_response(ans)
        now_2 = utils.now()

        if res:
            convo_item.model = current_model
            duration = now_2 - now
            convo_item.ai = res
            convo_item.duration = duration
            tps_duration = duration

            if start_gen > 0:
                stream_duration = now_2 - start_gen

                if stream_duration > 0.2:
                    tps_duration = stream_duration

            tokens_per_second = self.calculate_tokens_per_second(
                res, tps_duration, model
            )

            if tokens_per_second is not None:
                try:
                    convo_item.tokens_per_second = tokens_per_second
                except Exception:
                    pass

            tabconvo.convo.update()
            self.last_response = res

            if args.durations:
                word = utils.singular_or_plural(
                    duration, app.lang("time_second"), app.lang("time_seconds")
                )

                display.print(
                    f"{app.lang('duration')}: {duration:.2f} {word}", tab_id=tab_id
                )

        if removed_tools and args.debug:
            display.print("(Tools were removed for this to work)", tab_id=tab_id)

        if args.auto_last_model:
            modelcontrol.add_model(current_model)

        self.stream_date = now_2

    def process_stream(
        self,
        output: ModelResponse | CustomStreamWrapper,
        job: Job,
        stop_event: threading.Event,
    ) -> tuple[str, float, set[str]]:
        from litellm.exceptions import (
            InternalServerError,
            NotFoundError,
            RateLimitError,
            Timeout,
        )

        tab_id = job.tab_id
        broken = False
        in_thinking_block = False
        in_literal_thinking_block = False
        first_content = False
        first_token_time = 0.0
        token_printed = False
        buffer_date = 0.0
        tokens: list[str] = []
        buffer: list[str] = []
        tool_calls_buffer: ToolCallsBuffer = {}
        has_tool_calls = False
        response_models: set[str] = set()
        max_tokens_reached = False

        def print_buffer() -> None:
            if not len(buffer):
                return

            display.insert(
                "".join(buffer),
                tab_id=tab_id,
                to_bottom=args.auto_scroll,
            )

            buffer.clear()

        def is_whitespace_only(token: str) -> bool:
            return (token != "\n") and (not token.strip())

        def add_token(new_token: str) -> None:
            if (new_token == "\n") and (len(tokens) >= 2):
                if (tokens[-2] == "\n") and is_whitespace_only(tokens[-1]):
                    tokens.pop()

            if (new_token == "\n") and (len(tokens) >= 2):
                if (tokens[-1] == "\n") and (tokens[-2] == "\n"):
                    return

            tokens.append(new_token)

        try:
            for chunk in output:
                if stop_event.is_set():  # <-- local event
                    broken = True
                    break

                if not chunk:
                    continue

                chunk_model = getattr(chunk, "model", None)

                if chunk_model:
                    response_models.add(chunk_model)

                tokens_to_process: list[str] = []
                choices = getattr(chunk, "choices", None)

                if choices:
                    delta = choices[0].delta

                    if hasattr(delta, "tool_calls") and delta.tool_calls:
                        for tool_call in delta.tool_calls:
                            index = getattr(tool_call, "index", None)

                            if index is not None:
                                str_index = str(index)
                            else:
                                str_index = "0"

                            has_tool_calls = True

                            if str_index not in tool_calls_buffer:
                                tool_calls_buffer[str_index] = {
                                    "id": "",
                                    "type": "function",
                                    "function": {"name": "", "arguments": ""},
                                }

                            if hasattr(tool_call, "id") and tool_call.id:
                                tool_calls_buffer[str_index]["id"] = tool_call.id

                            if hasattr(tool_call, "function") and tool_call.function:
                                if (
                                    hasattr(tool_call.function, "name")
                                    and tool_call.function.name
                                ):
                                    tool_calls_buffer[str_index]["function"]["name"] = (
                                        tool_call.function.name
                                    )
                                if (
                                    hasattr(tool_call.function, "arguments")
                                    and tool_call.function.arguments
                                ):
                                    tool_calls_buffer[str_index]["function"][
                                        "arguments"
                                    ] += tool_call.function.arguments

                    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                        if args.show_thinking:
                            if not in_thinking_block:
                                in_thinking_block = True
                                tokens_to_process.append("<think>\n")

                            tokens_to_process.append(delta.reasoning_content)
                        else:
                            in_thinking_block = True

                    if hasattr(delta, "content") and delta.content:
                        if in_thinking_block:
                            in_thinking_block = False

                            if args.show_thinking:
                                tokens_to_process.append("\n</think>\n")

                        content = delta.content

                        if not args.show_thinking:
                            if "<think>" in content and "</think>" in content:
                                parts = content.split("<think>")
                                pre = parts[0]
                                post = parts[1].split("</think>")[-1]
                                content = pre + post
                                in_literal_thinking_block = False
                            elif "<think>" in content:
                                in_literal_thinking_block = True
                                content = content.split("<think>")[0]
                            elif "</think>" in content and in_literal_thinking_block:
                                in_literal_thinking_block = False
                                content = content.split("</think>")[-1]
                            elif in_literal_thinking_block:
                                content = ""

                        if content:
                            tokens_to_process.append(content)

                    finish_reason = getattr(choices[0], "finish_reason", None)

                    if finish_reason == "length":
                        max_tokens_reached = True
                else:
                    continue

                for token in tokens_to_process:
                    if token:
                        if not first_content:
                            display.remove_last_ai(tab_id)
                            display.prompt("ai", tab_id=tab_id, model=job.model)
                            first_content = True
                            first_token_time = utils.now()

                        if token == "\n":
                            if not token_printed:
                                continue

                        c_token = token

                        if not token_printed:
                            c_token = token.lstrip()
                            token_printed = True

                        add_token(c_token)
                        buffer.append(c_token)
                        now = utils.now()

                        if (now - buffer_date) >= args.delay:
                            print_buffer()
                            buffer_date = now

            if in_thinking_block and args.show_thinking:
                closing_tag = "\n</think>\n"
                add_token(closing_tag)
                buffer.append(closing_tag)

            if tool_calls_buffer and has_tool_calls and (not broken):
                print_buffer()

                if not first_content:
                    desc = self.describe_tool_calls_from_buffer(tool_calls_buffer)

                    if not desc:
                        desc = "Using tools..."

                    display.remove_last_ai(tab_id)
                    display.prompt("ai", text=desc, tab_id=tab_id, model=job.model)

                content_str = "".join(tokens)

                tool_response = self.handle_tool_calls(
                    tool_calls_buffer, job, content=content_str
                )

                if tool_response:
                    if not first_content:
                        display.remove_last_ai(tab_id)
                        display.prompt("ai", tab_id=tab_id, model=job.model)
                    elif (
                        content_str
                        and (not content_str[-1].isspace())
                        and (not tool_response[0].isspace())
                    ):
                        tool_response = " " + tool_response

                    tokens.append(tool_response)

                    display.insert(
                        tool_response,
                        tab_id=tab_id,
                        to_bottom=args.auto_scroll,
                    )
                elif not first_content:
                    if not stop_event.is_set():
                        display.remove_last_ai(tab_id)

        except InternalServerError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            display.print(
                app.lang("model_overloaded"),
                tab_id=tab_id,
            )

            broken = True
        except NotFoundError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            display.print(
                app.lang("model_not_found"),
                tab_id=tab_id,
            )

            broken = True
        except RateLimitError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            display.print(
                app.lang("model_rate_limit"),
                tab_id=tab_id,
            )

            broken = True
        except Timeout as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            display.print(
                app.lang("model_timeout"),
                tab_id=tab_id,
            )

            broken = True
        except BaseException as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            display.print(
                f"Error: {e}",
                tab_id=tab_id,
            )

            broken = True

        if not broken:
            print_buffer()

            if max_tokens_reached:
                display.print(app.lang("model_max_tokens"), tab_id=tab_id)

        return "".join(tokens), first_token_time, response_models

    def process_instant(
        self,
        output: ModelResponse | Any | CustomStreamWrapper,
        job: Job,
        stop_event: threading.Event,
    ) -> tuple[str, float, set[str]]:
        from litellm import completion

        tab_id = job.tab_id
        model = job.model
        response_models: set[str] = set()
        output_model = getattr(output, "model", None)

        if output_model:
            response_models.add(output_model)

        try:
            if stop_event.is_set():
                return "", 0.0, response_models

            choices = getattr(output, "choices", None)

            if not choices or not choices[0]:
                return "", 0.0, response_models

            message = choices[0].message

            if hasattr(message, "tool_calls") and message.tool_calls:
                tool_messages: list[dict[str, Any]] = []
                assistant_tool_calls: list[dict[str, Any]] = []

                for tool_call in message.tool_calls:
                    fn_name = getattr(tool_call.function, "name", "")
                    fn_args_raw = getattr(tool_call.function, "arguments", None)
                    tool_call_id = getattr(tool_call, "id", "")
                    custom_toolfuncs = job.prompt.get("custom_toolfuncs", {})

                    if fn_name in custom_toolfuncs:
                        toolfunc = custom_toolfuncs[fn_name]
                    else:
                        toolfunc = self.toolfuncs.get(fn_name)

                    exec_args: dict[str, Any] = {}
                    args_str_for_assistant = "{}"

                    try:
                        if isinstance(fn_args_raw, str):
                            fn_args_raw_str = fn_args_raw.strip()

                            exec_args = (
                                json.loads(fn_args_raw_str) if fn_args_raw_str else {}
                            )

                            args_str_for_assistant = fn_args_raw_str or "{}"
                        elif isinstance(fn_args_raw, dict):
                            exec_args = fn_args_raw
                            args_str_for_assistant = json.dumps(fn_args_raw)
                        else:
                            exec_args = {}
                            args_str_for_assistant = "{}"
                    except Exception:
                        exec_args = {}

                        try:
                            args_str_for_assistant = (
                                fn_args_raw
                                if isinstance(fn_args_raw, str)
                                else json.dumps({})
                            )
                        except Exception:
                            args_str_for_assistant = "{}"

                    assistant_tool_calls.append(
                        {
                            "id": tool_call_id,
                            "type": "function",
                            "function": {
                                "name": fn_name,
                                "arguments": args_str_for_assistant,
                            },
                        }
                    )

                    if not toolfunc:
                        continue

                    try:
                        if fn_name == "generate_document":
                            exec_args["tab_id"] = tab_id

                        result = toolfunc(**exec_args)

                        tool_messages.append(
                            {
                                "tool_call_id": tool_call_id,
                                "role": "tool",
                                "name": fn_name,
                                "content": str(result),
                            }
                        )
                    except Exception as e:
                        tool_messages.append(
                            {
                                "tool_call_id": tool_call_id,
                                "role": "tool",
                                "name": fn_name,
                                "content": f"Error executing function: {e}",
                            }
                        )

                if tool_messages:
                    tabconvo = display.get_tab_convo(tab_id)

                    if tabconvo and tabconvo.convo.items:
                        messages: list[dict[str, Any]] = []
                        last_item = tabconvo.convo.items[-1]
                        user_content = getattr(last_item, "user", "")

                        if config.system:
                            system = system_prompt.get_system(user_content)
                            messages.append({"role": "system", "content": system})

                        if user_content:
                            messages.append({"role": "user", "content": user_content})

                        ast_msg: dict[str, Any] = {
                            "role": "assistant",
                            "tool_calls": assistant_tool_calls,
                        }

                        if hasattr(message, "content") and message.content:
                            ast_msg["content"] = message.content

                        if (
                            hasattr(message, "reasoning_content")
                            and message.reasoning_content
                        ):
                            ast_msg["reasoning_content"] = message.reasoning_content
                        elif self.model_is_kimi(model):
                            ast_msg["reasoning_content"] = ""

                        messages.append(ast_msg)
                        messages.extend(tool_messages)

                        original_question = (
                            user_content if user_content else "the user's question"
                        )

                        has_web_search = any(
                            tc["function"]["name"] == "web_search"
                            for tc in assistant_tool_calls
                        )

                        if has_web_search:
                            follow_up_prompt = (
                                f"Based on the web search results provided above, please provide a comprehensive and detailed "
                                f'answer to this question: "{original_question}"\n\nUse the specific information, facts, '
                                f"and details from the search results to give an accurate, informative, and up-to-date response. "
                                f"Include relevant details, dates, numbers, and context from the search results in your answer. "
                                f"If you need more information, you can perform another search or visit specific URLs. "
                                f"Otherwise, provide your final answer."
                            )
                        else:
                            follow_up_prompt = f'Here are the results from the tool execution. Please use them to answer the user\'s request: "{original_question}". If you need more information, you can use the tools again.'

                        messages.append(
                            {
                                "role": "user",
                                "content": follow_up_prompt,
                            }
                        )

                        gen_config = self.get_gen_config(
                            messages, model, tab_id=tab_id, prompt=job.prompt
                        )

                        iteration = 0

                        while iteration < args.max_tool_iterations:
                            if stop_event.is_set():
                                return "", 0.0, response_models

                            try:
                                follow_up = completion(
                                    **gen_config, timeout=args.tools_timeout
                                )
                            except Exception as e:
                                utils.error(e)
                                err_msg = f"\n\nError getting follow-up response: {e}"
                                display.remove_last_ai(tab_id)
                                display.prompt("ai", tab_id=tab_id, model=job.model)
                                display.insert(err_msg, tab_id=tab_id)
                                return err_msg, 0.0, response_models

                            fu_model = getattr(follow_up, "model", None)

                            if fu_model:
                                response_models.add(fu_model)

                            choices = getattr(follow_up, "choices", None)

                            if not choices or not choices[0]:
                                return "", 0.0, response_models

                            message = choices[0].message
                            content = message.content

                            if hasattr(message, "tool_calls") and message.tool_calls:
                                follow_up_ast_msg: dict[str, Any] = {
                                    "role": "assistant",
                                    "tool_calls": [],
                                }

                                tool_calls_dict = [
                                    {
                                        "id": getattr(tc, "id", ""),
                                        "type": "function",
                                        "function": {
                                            "name": getattr(tc.function, "name", ""),
                                            "arguments": getattr(
                                                tc.function, "arguments", ""
                                            ),
                                        },
                                    }
                                    for tc in message.tool_calls
                                ]

                                follow_up_ast_msg["tool_calls"] = tool_calls_dict

                                if content:
                                    follow_up_ast_msg["content"] = content

                                if (
                                    hasattr(message, "reasoning_content")
                                    and message.reasoning_content
                                ):
                                    follow_up_ast_msg["reasoning_content"] = (
                                        message.reasoning_content
                                    )

                                elif self.model_is_kimi(model):
                                    follow_up_ast_msg["reasoning_content"] = ""

                                messages.append(follow_up_ast_msg)
                                new_tool_messages = []

                                for tc in message.tool_calls:
                                    fn_name = getattr(tc.function, "name", "")
                                    fn_args_str = getattr(tc.function, "arguments", "")
                                    tc_id = getattr(tc, "id", "")
                                    toolfunc = self.toolfuncs.get(fn_name)

                                    if toolfunc:
                                        try:
                                            fn_args = (
                                                json.loads(fn_args_str)
                                                if fn_args_str
                                                else {}
                                            )

                                            if fn_name == "generate_document":
                                                fn_args["tab_id"] = tab_id

                                            result = toolfunc(**fn_args)

                                            new_tool_messages.append(
                                                {
                                                    "tool_call_id": tc_id,
                                                    "role": "tool",
                                                    "name": fn_name,
                                                    "content": str(result),
                                                }
                                            )
                                        except Exception as e:
                                            new_tool_messages.append(
                                                {
                                                    "tool_call_id": tc_id,
                                                    "role": "tool",
                                                    "name": fn_name,
                                                    "content": f"Error: {e}",
                                                }
                                            )

                                messages.extend(new_tool_messages)

                                has_new_web_search = any(
                                    getattr(tc.function, "name", "") == "web_search"
                                    for tc in message.tool_calls
                                )

                                if has_new_web_search:
                                    messages.append(
                                        {
                                            "role": "user",
                                            "content": "Here are the new search results. If you need more information, you can perform another search or visit specific URLs. Otherwise, provide your final answer.",
                                        }
                                    )
                                else:
                                    messages.append(
                                        {
                                            "role": "user",
                                            "content": "Here are the results from the new tool execution. If you need more information, you can use the tools again. Otherwise, provide your final answer.",
                                        }
                                    )

                                gen_config["messages"] = messages
                                iteration += 1
                            else:
                                if content:
                                    response = content.strip()
                                    display.remove_last_ai(tab_id)
                                    display.prompt("ai", tab_id=tab_id, model=job.model)
                                    display.insert(response, tab_id=tab_id)
                                    return str(response), 0.0, response_models

                                return "", 0.0, response_models

                return "", 0.0, response_models

            if not message.content:
                return "", 0.0, response_models

            response = message.content.strip()
            response = utils.clean_lines(response)

            if response:
                display.remove_last_ai(tab_id)
                display.prompt("ai", tab_id=tab_id, model=job.model)
                display.insert(response, tab_id=tab_id)
                finish_reason = getattr(choices[0], "finish_reason", None)

                if finish_reason == "length":
                    display.print(app.lang("model_max_tokens"), tab_id=tab_id)

                return str(response), 0.0, response_models
        except BaseException as e:
            utils.error(e)

        return "", 0.0, response_models

    def generate_image(self, prompt: str | None, tab_id: str | None = None) -> None:
        if not prompt:
            return

        if not prompt.strip():
            return

        if not tab_id:
            tab_id = display.current_tab

        model = args.image_model
        job = Job(tab_id, {"text": prompt}, model)
        job.is_image = True

        if not self.get_api_keys(job):
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        self.stop_stream(job.tab_id, restarting=True)
        stop_event = threading.Event()
        self.stop_events[job.tab_id] = stop_event

        def wrapper(job: Job, event: threading.Event) -> None:
            self.streaming_tabs.add(job.tab_id)
            app.root.after(0, app.do_checks)

            try:
                self.do_generate_image(job, event)
            finally:

                def finalize(
                    t_id: str = job.tab_id, e: threading.Event = event
                ) -> None:
                    if self.stop_events.get(t_id) is e:
                        self.streaming_tabs.discard(t_id)
                        self.stream_threads.pop(t_id, None)
                        self.stop_events.pop(t_id, None)
                        display.stream_ended(t_id)
                        app.on_stream_ended(t_id)

                app.root.after(0, finalize)

        thread = threading.Thread(target=lambda: wrapper(job, stop_event))
        self.stream_threads[job.tab_id] = thread
        thread.daemon = True
        thread.start()

    def do_generate_image(self, job: Job, event: threading.Event) -> None:
        import litellm

        litellm.suppress_debug_info = not args.debug
        prompt = job.prompt.get("text", "")
        prompt = prompt[: args.image_prompt_max].strip()
        tab_id = job.tab_id

        try:
            display.stream_started(tab_id)

            display.prompt(
                "user", text=prompt, tab_id=tab_id, original=prompt, model=job.model
            )

            display.prompt(
                "ai", text=args.generating_text, tab_id=tab_id, model=job.model
            )

            time_start = utils.now()
            provider = self.get_provider(job.model)
            model = f"{provider}/{job.model}"

            response = litellm.image_generation(
                n=1,
                prompt=prompt,
                size=args.image_size,
                model=model,
                quality=args.image_quality,
            )

            if event.is_set():
                return

            if not response or not response.data or not response.data[0]:
                return

            img_obj = response.data[0]
            b64_json = getattr(img_obj, "b64_json", None)

            if not b64_json:
                display.print(app.lang("model_no_image"))
                return

            img_path = self.save_image(b64_json)
            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo:
                return

            time_end = utils.now()
            time_diff = time_end - time_start
            display.remove_last_ai(tab_id)

            if args.link_images:
                display.prompt("ai", text=img_path, tab_id=tab_id, model=job.model)
            else:
                display.prompt(
                    "ai", text=app.lang("image_created"), tab_id=tab_id, model=job.model
                )

            log_dict: dict[str, Any] = {}
            log_dict["user"] = prompt
            log_dict["ai"] = img_path
            log_dict["date"] = time_end
            log_dict["duration"] = time_diff
            log_dict["model"] = job.model
            log_dict["seed"] = config.seed
            log_dict["history"] = config.history
            log_dict["max_tokens"] = config.max_tokens
            log_dict["temperature"] = config.temperature
            log_dict["files"] = []
            tabconvo.convo.add(log_dict)
            tabconvo.convo.update()
        except BaseException as e:
            display.print(app.lang("model_image_error"))
            utils.error(e)

    def set_openai_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.openai_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.openai_key, exist_ok=True)

            filesctrl.write(path, key)
            self.read_openai_key()

        self.read_openai_key()

        Dialog.show_input(
            "OpenAI API Key",
            lambda text: action(text),
            mode="password",
            value=self.openai_key,
        )

    def set_google_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.google_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.google_key, exist_ok=True)

            filesctrl.write(path, key)
            self.read_google_key()

        self.read_google_key()

        Dialog.show_input(
            "Google API Key",
            lambda text: action(text),
            mode="password",
            value=self.google_key,
        )

    def set_anthropic_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.anthropic_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.anthropic_key, exist_ok=True)

            filesctrl.write(path, key)
            self.read_anthropic_key()

        self.read_anthropic_key()

        Dialog.show_input(
            "Anthropic API Key",
            lambda text: action(text),
            mode="password",
            value=self.anthropic_key,
        )

    def set_moonshot_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.moonshot_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.moonshot_key, exist_ok=True)

            filesctrl.write(path, key)
            self.read_moonshot_key()

        self.read_moonshot_key()

        Dialog.show_input(
            "Moonshot API Key",
            lambda text: action(text),
            mode="password",
            value=self.moonshot_key,
        )

    def set_openrouter_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.openrouter_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.openrouter_key, exist_ok=True)

            filesctrl.write(path, key)
            self.read_openrouter_key()

        self.read_openrouter_key()

        Dialog.show_input(
            "OpenRouter API Key",
            lambda text: action(text),
            mode="password",
            value=self.openrouter_key,
        )

    def check_dot(self, text: str) -> str:
        if not text:
            return ""

        chars = [".", ",", ";", "!", "?"]

        if text[-1] in chars:
            return text + " "

        return text + ". "

    def image_to_base64(self, path_str: str) -> str | None:
        path = Path(path_str)
        ext = path.suffix.lower()
        mime_type = "image/jpeg"

        if ext == ".png":
            mime_type = "image/png"
        elif ext == ".gif":
            mime_type = "image/gif"
        elif ext == ".webp":
            mime_type = "image/webp"

        try:
            with path.open("rb") as img_file:
                base64_data = base64.b64encode(img_file.read()).decode("utf-8")
                return f"data:{mime_type};base64,{base64_data}"
        except BaseException as e:
            utils.error(e)
            return None

    def release_lock(self) -> None:
        try:
            self.lock.release()
        except RuntimeError:
            pass

    def read_file(self, path: str) -> str:
        text = ""
        is_pdf = path.lower().split("?")[0].endswith(".pdf")

        if utils.is_url(path):
            try:
                response = requests.get(path, timeout=self.read_file_timeout)

                if response.status_code == 200:
                    if is_pdf:
                        try:
                            import pypdf

                            pdf_file = io.BytesIO(response.content)
                            reader = pypdf.PdfReader(pdf_file)

                            text = "\n".join(
                                page.extract_text()
                                for page in reader.pages
                                if page.extract_text()
                            )
                        except ImportError:
                            utils.error("pypdf is required to read PDF files")
                        except Exception as e:
                            utils.error(e)
                    else:
                        text = str(response.text)
            except BaseException as e:
                utils.error(e)
        else:
            try:
                if is_pdf:
                    try:
                        import pypdf

                        reader = pypdf.PdfReader(path)

                        text = "\n".join(
                            page.extract_text()
                            for page in reader.pages
                            if page.extract_text()
                        )
                    except ImportError:
                        utils.error("pypdf is required to read PDF files")
                    except Exception as e:
                        utils.error(e)
                else:
                    text = filesctrl.read(Path(path))
            except BaseException as e:
                utils.error(e)

        return text

    def calculate_tokens_per_second(
        self, text: str, duration: float, model: str
    ) -> float | None:
        if (not text) or (duration <= 0):
            return None

        tokens = self.count_tokens(text, model)

        if not tokens:
            return None

        try:
            return round(tokens / duration, 2)
        except BaseException:
            return None

    def count_tokens(self, text: str, model: str) -> int | None:
        import tiktoken

        if not text:
            return None

        try:
            encoder = tiktoken.encoding_for_model(model)
            return len(encoder.encode(text))
        except BaseException:
            pass

        try:
            return len(text.split())
        except BaseException:
            return None

    def get_stop_list(self) -> list[str] | None:
        stop_list = config.stop.split(";;") if config.stop else None

        if stop_list:
            stop_list = [item.strip() for item in stop_list]

        return stop_list

    def long_url(self, text: str) -> bool:
        if " " in text:
            return False

        if utils.is_url(text):
            if len(text) > 100:
                return True

        return False

    def get_models(self) -> list[str]:
        models = config.models
        return [variables.replace_variables(m) for m in models]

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

    def memory_create_file(self, file_path: str, content: str) -> dict[str, Any]:
        from .paths import paths

        if not file_path:
            return {"error": "file_path is required for create operation"}

        full_path = paths.memories / file_path

        # Security check to prevent directory traversal
        if not str(full_path.resolve()).startswith(str(paths.memories.resolve())):
            return {"error": "Access denied: Cannot access files outside /memories"}

        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")
        return {"success": f"Created file: /memories/{file_path}", "content": content}

    def memory_view_file(self, file_path: str) -> dict[str, Any]:
        from .paths import paths

        if not file_path:
            return {"error": "file_path is required for view operation"}

        full_path = paths.memories / file_path

        if not str(full_path.resolve()).startswith(str(paths.memories.resolve())):
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.exists():
            return {"error": f"File not found: /memories/{file_path}"}

        content = full_path.read_text(encoding="utf-8", errors="replace")
        return {"success": f"Read file: /memories/{file_path}", "content": content}

    def memory_append_file(self, file_path: str, content: str) -> dict[str, Any]:
        from .paths import paths

        if not file_path:
            return {"error": "file_path is required for append operation"}

        if not content:
            return {"error": "content is required for append operation"}

        full_path = paths.memories / file_path

        if not str(full_path.resolve()).startswith(str(paths.memories.resolve())):
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.exists():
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
        from .paths import paths

        if not file_path:
            return {"error": "file_path is required for str_replace operation"}

        if not old_str:
            return {"error": "old_str is required for str_replace operation"}

        full_path = paths.memories / file_path

        if not str(full_path.resolve()).startswith(str(paths.memories.resolve())):
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.exists():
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

    def memory_list_files(self) -> dict[str, Any]:
        from .paths import paths

        files = []

        for file_path in paths.memories.rglob("*"):
            if file_path.is_file():
                relative_path = file_path.relative_to(paths.memories)

                files.append(
                    {
                        "path": str(relative_path),
                        "size": file_path.stat().st_size,
                    }
                )

        return {"success": f"Found {len(files)} files", "files": files}

    def memory_delete_file(self, file_path: str) -> dict[str, Any]:
        from .paths import paths

        if not file_path:
            return {"error": "file_path is required for delete operation"}

        full_path = paths.memories / file_path

        if not str(full_path.resolve()).startswith(str(paths.memories.resolve())):
            return {"error": "Access denied: Cannot access files outside /memories"}

        if not full_path.exists():
            return {"error": f"File not found: /memories/{file_path}"}

        try:
            full_path.unlink()
            return {"success": f"Deleted file: /memories/{file_path}"}
        except Exception as e:
            return {"error": f"Failed to delete file: {e}"}

    def web_search(self, query: str) -> str:
        try:
            return search.web_search(query)
        except Exception as e:
            error_msg = f"Error performing web search: {e}"
            utils.error(error_msg)
            return error_msg

    def read_url(self, url: str) -> str:
        try:
            return search.read_url(url)
        except Exception as e:
            error_msg = f"Error reading URL: {e}"
            utils.error(error_msg)
            return error_msg

    def search_wikipedia(self, query: str) -> str:
        try:
            return search.search_wikipedia(query)
        except Exception as e:
            error_msg = f"Error performing Wikipedia search: {e}"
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

    def handle_tool_calls(
        self, tool_calls_buffer: ToolCallsBuffer, job: Job, content: str = ""
    ) -> str:
        from litellm import completion

        tab_id = job.tab_id
        model = job.model
        stop_event = self.stop_events.get(tab_id)

        try:
            tool_calls = []
            tool_messages = []

            for tool_call_data in tool_calls_buffer.values():
                if stop_event and stop_event.is_set():
                    break

                if not tool_call_data["function"]["name"]:
                    continue

                fn_name = tool_call_data["function"]["name"]
                fn_args_str = tool_call_data["function"]["arguments"]
                tool_call_id = tool_call_data["id"]
                custom_toolfuncs = job.prompt.get("custom_toolfuncs", {})

                if fn_name in custom_toolfuncs:
                    toolfunc = custom_toolfuncs[fn_name]
                else:
                    toolfunc = self.toolfuncs.get(fn_name)

                if not toolfunc:
                    continue

                tool_calls.append(
                    {
                        "id": tool_call_id,
                        "type": "function",
                        "function": {"name": fn_name, "arguments": fn_args_str},
                    }
                )

                try:
                    fn_args = json.loads(fn_args_str) if fn_args_str else {}

                    if fn_name == "generate_document":
                        fn_args["tab_id"] = tab_id

                    result = toolfunc(**fn_args)

                    tool_messages.append(
                        {
                            "tool_call_id": tool_call_id,
                            "role": "tool",
                            "name": fn_name,
                            "content": str(result),
                        }
                    )
                except json.JSONDecodeError:
                    continue
                except Exception as e:
                    tool_messages.append(
                        {
                            "tool_call_id": tool_call_id,
                            "role": "tool",
                            "name": fn_name,
                            "content": f"Error executing function: {e}",
                        }
                    )

            if stop_event and stop_event.is_set():
                return ""

            if not tool_messages:
                return ""

            if len(tool_calls) == 1:
                name = tool_calls[0]["function"]["name"]

                # Don't feed image base64 back into the LLM context
                # Just return the image markdown directly to be rendered
                if name == "generate_image":
                    if args.link_images:
                        return str(tool_messages[0]["content"])

                    return app.lang("image_created")

            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo or not tabconvo.convo.items:
                return ""

            messages: list[dict[str, Any]] = []
            last_item = tabconvo.convo.items[-1]
            user_content = getattr(last_item, "user", "")

            if config.system:
                system = system_prompt.get_system(user_content)
                messages.append({"role": "system", "content": system})

            if config.memory_tool == "yes":
                try:
                    memories = self.memory_list_files()

                    memory_block = {
                        "role": "system",
                        "content": f"Current memory files status: {json.dumps(memories, indent=2)}",
                        "cache_control": {"type": "ephemeral"},
                    }

                    messages.append(memory_block)
                except Exception:
                    pass

            if user_content:
                messages.append({"role": "user", "content": user_content})

            ast_msg: dict[str, Any] = {"role": "assistant", "tool_calls": tool_calls}

            if content:
                ast_msg["content"] = content

                if "<think>" in content and "</think>" in content:
                    try:
                        ast_msg["reasoning_content"] = (
                            content.split("<think>")[1].split("</think>")[0].strip()
                        )
                    except IndexError:
                        pass

            if "reasoning_content" not in ast_msg and self.model_is_kimi(model):
                ast_msg["reasoning_content"] = ""

            messages.append(ast_msg)
            messages.extend(tool_messages)
            original_question = user_content if user_content else "the user's question"

            # Determine follow-up prompt based on tools used
            has_web_search = any(
                tc["function"]["name"] == "web_search" for tc in tool_calls
            )

            if has_web_search:
                follow_up_prompt = (
                    f"Based on the web search results provided above, please provide a comprehensive and detailed "
                    f'answer to this question: "{original_question}"\n\nUse the specific information, facts, '
                    f"and details from the search results to give an accurate, informative, and up-to-date response. "
                    f"Include relevant details, dates, numbers, and context from the search results in your answer. "
                    f"If you need more information, you can perform another search or visit specific URLs. "
                    f"Otherwise, provide your final answer."
                )
            else:
                follow_up_prompt = f'Here are the results from the tool execution. Please use them to answer the user\'s request: "{original_question}". If you need more information, you can use the tools again.'

            messages.append(
                {
                    "role": "user",
                    "content": follow_up_prompt,
                }
            )

            gen_config = self.get_gen_config(
                messages, model, tab_id=tab_id, prompt=job.prompt
            )

            gen_config["stream"] = False
            iteration = 0
            final_content = ""
            created_docs = []
            created_images = []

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

            while iteration < args.max_tool_iterations:
                if stop_event and stop_event.is_set():
                    return ""

                try:
                    response = completion(**gen_config, timeout=args.tools_timeout)
                    choices = getattr(response, "choices", None)

                    if not choices or not choices[0]:
                        return "\n\nError: No choices in response"

                    message = choices[0].message
                    content = message.content

                    if hasattr(message, "tool_calls") and message.tool_calls:
                        follow_up_ast_msg: dict[str, Any] = {
                            "role": "assistant",
                            "tool_calls": [],
                        }

                        tool_calls_dict = [
                            {
                                "id": getattr(tc, "id", ""),
                                "type": "function",
                                "function": {
                                    "name": getattr(tc.function, "name", ""),
                                    "arguments": getattr(tc.function, "arguments", ""),
                                },
                            }
                            for tc in message.tool_calls
                        ]

                        follow_up_ast_msg["tool_calls"] = tool_calls_dict

                        if content:
                            follow_up_ast_msg["content"] = content

                        if (
                            hasattr(message, "reasoning_content")
                            and message.reasoning_content
                        ):
                            follow_up_ast_msg["reasoning_content"] = (
                                message.reasoning_content
                            )
                        elif self.model_is_kimi(model):
                            follow_up_ast_msg["reasoning_content"] = ""

                        messages.append(follow_up_ast_msg)
                        new_tool_messages = []

                        for tc in message.tool_calls:
                            if stop_event and stop_event.is_set():
                                return ""

                            fn_name = getattr(tc.function, "name", "")
                            fn_args_str = getattr(tc.function, "arguments", "")
                            tc_id = getattr(tc, "id", "")
                            toolfunc = self.toolfuncs.get(fn_name)

                            if toolfunc:
                                try:
                                    fn_args = (
                                        json.loads(fn_args_str) if fn_args_str else {}
                                    )

                                    if fn_name == "generate_document":
                                        fn_args["tab_id"] = tab_id

                                    result = toolfunc(**fn_args)

                                    new_tool_messages.append(
                                        {
                                            "tool_call_id": tc_id,
                                            "role": "tool",
                                            "name": fn_name,
                                            "content": str(result),
                                        }
                                    )
                                except Exception as e:
                                    new_tool_messages.append(
                                        {
                                            "tool_call_id": tc_id,
                                            "role": "tool",
                                            "name": fn_name,
                                            "content": f"Error: {e}",
                                        }
                                    )

                        messages.extend(new_tool_messages)

                        has_new_web_search = any(
                            getattr(tc.function, "name", "") == "web_search"
                            for tc in message.tool_calls
                        )

                        has_new_create_doc = any(
                            getattr(tc.function, "name", "") == "generate_document"
                            for tc in message.tool_calls
                        )

                        has_new_generate_image = any(
                            getattr(tc.function, "name", "") == "generate_image"
                            for tc in message.tool_calls
                        )

                        if has_new_web_search:
                            messages.append(
                                {
                                    "role": "user",
                                    "content": "Here are the new search results. If you need more information, you can perform another search or visit specific URLs. Otherwise, provide your final answer.",
                                }
                            )
                        elif has_new_create_doc:
                            messages.append(
                                {
                                    "role": "user",
                                    "content": "The document has been created. IMPORTANT: Do not output the content of any document or its path. If you still need to provide an answer to the user's request, do so now. Otherwise, provide only a simple, brief confirmation message.",
                                }
                            )
                        elif has_new_generate_image:
                            messages.append(
                                {
                                    "role": "user",
                                    "content": "The image has been generated. IMPORTANT: Do not output the image path. If you still need to provide an answer to the user's request, do so now. Otherwise, provide only a simple, brief confirmation message.",
                                }
                            )
                        else:
                            messages.append(
                                {
                                    "role": "user",
                                    "content": "Here are the results from the new tool execution. If you need more information, you can use the tools again. Otherwise, provide your final answer.",
                                }
                            )

                        gen_config["messages"] = messages
                        iteration += 1

                        for tm in new_tool_messages:
                            if (
                                tm["name"] == "generate_document"
                                and "Document created successfully at: "
                                in str(tm["content"])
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
                    else:
                        final_content = str(content) if content else ""
                        break

                except Exception as e:
                    utils.error(e)
                    return f"\n\nError getting follow-up response: {e}"

            if iteration == args.max_tool_iterations and (not final_content):
                final_content = f"\n\n(Reached maximum tool iterations ({args.max_tool_iterations}) without a final answer.)"

            if created_docs and args.link_documents:
                docs_text = "\n\n".join(
                    [f"{app.lang('detail_document')}: {p}" for p in created_docs]
                )

                if final_content:
                    final_content = f"{docs_text}\n\n{final_content}"
                else:
                    final_content = docs_text

            if created_images and args.link_images:
                images_text = "\n\n".join(
                    [f"{app.lang('detail_image')}: {p}" for p in created_images]
                )

                if final_content:
                    final_content = f"{images_text}\n\n{final_content}"
                else:
                    final_content = images_text

            if final_content:
                return final_content

            return "\n\n(Tool execution successful, but the model provided no text response.)"
        except Exception as e:
            utils.error(e)
            return f"\n\nError handling tool calls: {e}"

    def generate_title(self, tab_id: str, job: Job, model: str) -> None:
        import litellm

        prompt = job.prompt.get("text", "").strip()

        if not prompt:
            return

        prompt = prompt[: self.max_title_prompt].strip()

        try:
            target_model = args.title_model if args.title_model else model
            models_to_try = [target_model]

            if job.fallbacks and not args.title_model:
                models_to_try.extend(
                    fb_model
                    for fb_model in self.get_models()
                    if fb_model != target_model
                )

            title_messages = [
                {
                    "role": "system",
                    "content": "Generate a short 1-8 word label that describes the TOPIC or SUBJECT of the user's request. Do not answer the question. Summarize what the conversation is about. Return ONLY the title, without quotes, explanations, or punctuation. Use the same language as the user's prompt. If it's a question don't answer what you think the answer or topic is, focus on what the question was.",
                },
                {"role": "user", "content": prompt},
            ]

            def try_generate(current_model: str) -> bool:
                try:
                    gen_config = self.get_gen_config(
                        title_messages, current_model, tab_id=None, prompt=job.prompt
                    )

                    gen_config["stream"] = False
                    gen_config.pop("tools", None)
                    gen_config.pop("tool_choice", None)
                    response = litellm.completion(**gen_config)
                    choices = getattr(response, "choices", None)

                    if choices and choices[0]:
                        message = choices[0].message
                        content = getattr(message, "content", "")

                        if content:
                            title = content.strip().strip('"').strip("'")

                            if title:
                                app.root.after(
                                    0,
                                    lambda t=tab_id, txt=title: display.do_rename_tab(  # type: ignore
                                        t, txt, is_auto=True
                                    ),
                                )

                                return True
                except Exception as e:
                    utils.error(f"Title generation failed with {current_model}: {e}")

                return False

            for current_model in models_to_try:
                if try_generate(current_model):
                    return
        except Exception as e:
            utils.error(e)

    def get_gen_config(
        self,
        messages: list[dict[str, Any]],
        model: str,
        tab_id: str | None = None,
        prompt: PromptArg | None = None,
    ) -> dict[str, Any]:
        gen_config = {
            "messages": messages,
            "stream": config.stream == "yes",
            "temperature": config.temperature,
            "seed": config.seed,
            "stop": self.get_stop_list(),
        }

        if config.max_tokens:
            gen_config["max_tokens"] = config.max_tokens

        if self.model_is_gpt(model) or self.model_is_openrouter(model):
            gen_config.pop("stop", None)

        gen_config["tool_choice"] = "auto"
        tools: list[Any] = []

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

        if prompt and "custom_tools" in prompt:
            tools.extend(prompt["custom_tools"])

        if tools:
            gen_config["tools"] = tools
        else:
            del gen_config["tool_choice"]

        provider = self.get_provider(model)

        if self.model_is_openrouter(model):
            gen_config["model"] = model
        elif self.model_is_custom(model):
            if "::" in model:
                if model.endswith(".gguf"):
                    model = model.replace(".gguf", "")

                base_part, specific_model = model.split("::", 1)
                api_base = base_part.rstrip("/")

                if not api_base.endswith("/v1"):
                    api_base += "/v1"

                actual_model = specific_model.strip()
                custom_key = self.get_custom_key(api_base)
            else:
                api_base = model.rstrip("/")
                actual_model = "custom"
                fetch_base = api_base

                if not fetch_base.endswith("/v1"):
                    fetch_base += "/v1"

                api_base = fetch_base
                custom_key = self.get_custom_key(fetch_base)

                try:
                    headers = {}

                    if custom_key != "dummy":
                        headers["Authorization"] = f"Bearer {custom_key}"

                    resp = requests.get(
                        f"{fetch_base}/models", timeout=3, headers=headers
                    )

                    if resp.status_code == 200:
                        data = resp.json()

                        if "data" in data and len(data["data"]) > 0:
                            actual_model = data["data"][0].get("id", "custom")
                except Exception as e:
                    utils.error(f"Failed to fetch models from custom endpoint: {e}")

            gen_config["model"] = f"openai/{actual_model}"
            gen_config["api_base"] = api_base
            gen_config["api_key"] = custom_key
            gen_config.pop("tools", None)
            gen_config.pop("tool_choice", None)
        else:
            gen_config["model"] = f"{provider}/{model}"

        if self.model_is_kimi(model):
            gen_config.pop("temperature", None)

        return gen_config

    def prompt(self, text: str, tab_id: str | None = None) -> None:
        self.stream({"text": text}, tab_id=tab_id)

    def clean_response(self, res: str) -> str:
        res = res.strip()
        tag = "</think>"
        idx = res.find(tag)

        if idx == -1:
            return res

        end = idx + len(tag)
        before = res[:end]
        after = res[end:].strip()

        if after:
            return f"{before}\n\n{after}"

        return before

    def tool_generate_image(self, prompt: str) -> str:
        import litellm

        litellm.suppress_debug_info = not args.debug

        try:
            provider = self.get_provider(args.image_model)
            model = f"{provider}/{args.image_model}"

            response = litellm.image_generation(
                n=1,
                prompt=prompt[: args.image_prompt_max].strip(),
                size=args.image_size,
                model=model,
                quality=args.image_quality,
            )

            if not response or not response.data or not response.data[0]:
                return "Error: No image generated."

            img_obj = response.data[0]
            b64_json = getattr(img_obj, "b64_json", None)

            if b64_json:
                return self.save_image(b64_json)

            return "Error: No image data found in response."
        except Exception as e:
            return f"Error generating image: {e}"

    def save_image(self, b64_json: str) -> str:
        from .paths import paths

        if not b64_json:
            return ""

        try:
            paths.images.mkdir(parents=True, exist_ok=True)
            img_path = paths.images / f"gen_{int(time.time() * 1000)}.png"
            img_path.write_bytes(base64.b64decode(b64_json))
            return str(img_path)
        except Exception:
            return ""

    def tool_read_clipboard(self) -> str:
        try:
            return app.root.clipboard_get()
        except Exception as e:
            utils.error(e)
            return "Failed to read clipboard"

    def tool_write_clipboard(self, text: str) -> str:
        try:
            app.root.clipboard_clear()
            app.root.clipboard_append(text)
            return "Done"
        except Exception as e:
            utils.error(e)
            return "Failed to write to clipboard"

    def tool_generate_document(
        self, content: str, extension: str, tab_id: str = ""
    ) -> str:
        from .paths import paths

        try:
            now = time.time()

            self.doc_creation_timestamps = [
                t for t in self.doc_creation_timestamps if now - t < 60
            ]

            # Can only make 100 documents in 60 seconds
            if len(self.doc_creation_timestamps) >= 100:
                return "Error: Document creation rate limit exceeded."

            ext = extension
            self.doc_creation_timestamps.append(now)
            paths.documents.mkdir(parents=True, exist_ok=True)
            doc_path = paths.documents / f"gen_{int(time.time() * 1000)}.{ext}"
            doc_path.write_text(content, encoding="utf-8")
            return f"Document created successfully at: {doc_path}"
        except Exception as e:
            return f"Error creating document: {e}"

    def get_provider(self, model: str) -> str:
        provider = ""

        if self.model_is_openrouter(model):
            provider = "openrouter"
        elif self.model_is_gpt(model):
            provider = "openai"
        elif self.model_is_gemini(model):
            provider = "gemini"
        elif self.model_is_claude(model):
            provider = "anthropic"
        elif self.model_is_kimi(model):
            provider = "moonshot"
        elif self.model_is_custom(model):
            provider = "openai"
        else:
            provider = "custom"

        return provider


models = Models()
