from __future__ import annotations

# Standard
import os
import json
import base64
import threading
from pathlib import Path
from typing import Any, Callable

# Libraries
import time
import requests  # type: ignore
import litellm
import tiktoken
from litellm import completion
from litellm import image_generation
from litellm.exceptions import Timeout
from litellm.exceptions import InternalServerError
from litellm.exceptions import NotFoundError
from litellm.exceptions import RateLimitError
from litellm.types.utils import ModelResponse
from litellm.litellm_core_utils.streaming_handler import CustomStreamWrapper

# Modules
from .app import app
from .args import args
from .config import config
from .display import display
from .tips import tips
from .utils import utils
from .search import search
from .files import files as filesctrl
from .session import Item
from .variables import variables
from .fragments import fragments
from .filecontrol import filecontrol

litellm.drop_params = True

llama_cpp = utils.try_import("llama_cpp")

if llama_cpp:
    LlamaCPP = llama_cpp.Llama
    Llava15ChatHandler = llama_cpp.llama_chat_format.Llava15ChatHandler

    if hasattr(llama_cpp.llama_chat_format, "PaliGemmaChatHandler"):
        PaliGemmaChatHandler = llama_cpp.llama_chat_format.PaliGemmaChatHandler
    else:
        PaliGemmaChatHandler = None
else:
    LlamaCPP = None
    Llava15ChatHandler = None
    PaliGemmaChatHandler = None

PromptArg = dict[str, Any]
ToolCallsBuffer = dict[str, dict[str, Any]]


class Model:
    def __init__(self) -> None:
        self.mode = None
        self.lock = threading.Lock()
        self.stop_events: dict[str, threading.Event] = {}
        self.stream_threads: dict[str, threading.Thread] = {}
        self.streaming_tabs: set[str] = set()
        self.stream_loading_tabs: set[str] = set()
        self.model: LlamaCPP | None = None  # type: ignore
        self.model_loading = False
        self.loaded_model = ""
        self.loaded_format = ""
        self.loaded_provider = ""
        self.loaded_type = ""
        self.load_thread = threading.Thread()
        self.stream_date = 0.0
        self.last_response = ""
        self.icon_text = ""
        self.stream_timeout = 180
        self.tools_timeout = 60
        self.read_file_timeout = 10
        self.stop_stream_timeout = 5

        kerr = "Use the model menu to set it."
        self.openai_key_error = f"Error: OpenAI API key not found. {kerr}"
        self.google_key_error = f"Error: Google API key not found. {kerr}"
        self.anthropic_key_error = f"Error: Anthropic API key not found. {kerr}"
        self.moonshot_key_error = f"Error: Kimi API key not found. {kerr}"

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

        self.openai_key = ""
        self.google_key = ""
        self.anthropic_key = ""
        self.moonshot_key = ""

        self.search_tool_def = [
            {
                "name": "web_search",
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the internet for current information, recent events, news, facts, or any information that might not be in the training data. This tool searches multiple sources including DuckDuckGo, Wikipedia, and Google to find accurate, up-to-date information. Use this when the user asks about: recent events, current information, specific facts that need verification, geographical information (like capitals of countries), current statistics, news, or anything happening after the model's training cutoff date. The tool returns structured search results with titles, URLs, and content snippets that provide comprehensive and factual information.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query to use. Should be specific and keyword-focused for best results. For factual questions like 'capital of Zimbabwe', use clear, direct queries. Include relevant keywords that would help find the information the user is looking for.",
                            }
                        },
                        "required": ["query"],
                    },
                },
            },
        ]

        self.image_tool_def = [
            {
                "name": "generate_image",
                "type": "function",
                "function": {
                    "name": "generate_image",
                    "description": "Generate an image using the available image model based on a text prompt. Use this when the user explicitly asks to create, draw, or generate an image or picture.",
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

        self.memory_tool_def = {
            "name": "memory_tool",
            "description": "Manage a virtual /memories directory for persistent storage across conversations. Supports create, view, append, str_replace, and delete operations on text files.",
            "input_schema": {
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
            "cache_control": {"type": "ephemeral"},
        }

        self.toolfuncs: dict[str, Callable[..., Any]] = {
            "web_search": self.web_search,
            "memory_tool": self.handle_memory_tool,
            "generate_image": self.tool_generate_image,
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

        self.update_icon()
        self.start_auto_unload()

    def unload(self, announce: bool = False) -> None:
        if self.model_loading:
            return

        if not self.loaded_model:
            return

        self.stop_all_streams()

        if self.loaded_model and announce:
            msg = "Model unloaded"
            display.print(utils.emoji_text(msg, "unloaded"))

        self.clear_model()

    def model_is_gpt(self, name: str) -> bool:
        return name.startswith("gpt-")

    def model_is_gemini(self, name: str) -> bool:
        return name.startswith("gemini-")

    def model_is_claude(self, name: str) -> bool:
        return name.startswith("claude-")

    def model_is_kimi(self, name: str) -> bool:
        return name.startswith(("kimi-", "moonshot-"))

    def load(self, prompt: PromptArg | None = None, tab_id: str | None = None) -> None:
        if not tab_id:
            tab_id = display.current_tab

        if not self.get_model():
            display.print(
                "You must configure a model first."
                " It can be a local model which you can download"
                " from the HuggingFace website (or elsewhere), or a remote ChatGPT model by"
                " using your API key. Check the model menu on the top right.",
                tab_id=tab_id,
            )

            return

        if self.loaded_model == self.get_model():
            if self.loaded_format == config.format:
                return

        if self.model_is_gpt(self.get_model()):
            self.load_openai(tab_id, prompt)
            return

        if self.model_is_gemini(self.get_model()):
            self.load_google(tab_id, prompt)
            return

        if self.model_is_claude(self.get_model()):
            self.load_anthropic(tab_id, prompt)
            return

        if self.model_is_kimi(self.get_model()):
            self.load_moonshot(tab_id, prompt)
            return

        model_path = Path(self.get_model())

        if (not model_path.exists()) or (not model_path.is_file()):
            display.print("Error: Model not found. Check the path.", tab_id=tab_id)
            return

        def wrapper() -> None:
            self.lock.acquire()

            if not self.load_local(self.get_model(), tab_id):
                return

            if prompt:
                self.stream(prompt, tab_id)

        self.unload()
        self.stream_date = utils.now()
        self.load_thread = threading.Thread(target=lambda: wrapper())
        self.load_thread.daemon = True
        self.load_thread.start()

    def clear_model(self) -> None:
        self.model = None
        self.loaded_model = ""
        self.loaded_type = ""
        self.model_loading = False
        self.loaded_format = ""
        self.loaded_provider = ""
        self.stream_date = 0.0
        self.update_icon()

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

    def load_openai(
        self, tab_id: str, prompt: PromptArg | None = None, quiet: bool = False
    ) -> bool:
        self.read_openai_key()

        if not self.openai_key:
            display.print(self.openai_key_error)
            self.clear_model()
            return False

        try:
            now = utils.now()
            os.environ["OPENAI_API_KEY"] = self.openai_key

            if args.model_feedback and (not args.quiet) and (not quiet):
                msg = f"{self.get_model()} is ready to use"
                display.print(utils.emoji_text(msg, "remote"))

            if prompt:
                self.stream(prompt, tab_id)
        except BaseException as e:
            utils.error(e)
            display.print("Error: OpenAI failed to load.")
            self.clear_model()

        return True

    def load_google(
        self, tab_id: str, prompt: PromptArg | None = None, quiet: bool = False
    ) -> bool:
        self.read_google_key()

        if not self.google_key:
            display.print(self.google_key_error)
            self.clear_model()
            return False

        try:
            now = utils.now()
            os.environ["GOOGLE_API_KEY"] = self.google_key

            if args.model_feedback and (not args.quiet) and (not quiet):
                msg = f"{self.get_model()} is ready to use"
                display.print(utils.emoji_text(msg, "remote"))

            if prompt:
                self.stream(prompt, tab_id)
        except BaseException as e:
            utils.error(e)
            display.print("Error: Google failed to load.")
            self.clear_model()

        return True

    def load_anthropic(
        self, tab_id: str, prompt: PromptArg | None = None, quiet: bool = False
    ) -> bool:
        self.read_anthropic_key()

        if not self.anthropic_key:
            display.print(self.anthropic_key_error)
            self.clear_model()
            return False

        try:
            now = utils.now()
            os.environ["ANTHROPIC_API_KEY"] = self.anthropic_key

            if args.model_feedback and (not args.quiet) and (not quiet):
                msg = f"{self.get_model()} is ready to use"
                display.print(utils.emoji_text(msg, "remote"))

            if prompt:
                self.stream(prompt, tab_id)
        except BaseException as e:
            utils.error(e)
            display.print("Error: Anthropic failed to load.")
            self.clear_model()

        return True

    def load_moonshot(
        self, tab_id: str, prompt: PromptArg | None = None, quiet: bool = False
    ) -> bool:
        self.read_moonshot_key()

        if not self.moonshot_key:
            display.print(self.moonshot_key_error)
            self.clear_model()
            return False

        try:
            now = utils.now()
            os.environ["MOONSHOT_API_KEY"] = self.moonshot_key

            if args.model_feedback and (not args.quiet) and (not quiet):
                msg = f"{self.get_model()} is ready to use"
                display.print(utils.emoji_text(msg, "remote"))

            if prompt:
                self.stream(prompt, tab_id)
        except BaseException as e:
            utils.error(e)
            display.print("Error: Moonshot failed to load.")
            self.clear_model()

        return True

    def load_local(self, model: str, tab_id: str, quiet: bool = False) -> bool:
        from .app import app

        if not llama_cpp:
            self.no_llama_error()
            self.release_lock()
            return False

        self.model_loading = True
        now = utils.now()
        chat_format = config.format

        try:
            chat_handler = None

            if config.logits == "all":
                logits_all = True
            else:
                logits_all = False

            model_dir = Path(model).parent
            model_name = Path(model).name
            candidates = list(model_dir.glob("*mmproj*.gguf"))

            is_vision_model = False
            mmproj = None

            if candidates:
                best_match = candidates[0]
                max_overlap = 0

                for cand in candidates:
                    overlap = len(os.path.commonpath([cand.name, model_name]))

                    if overlap > max_overlap:
                        max_overlap = overlap
                        best_match = cand

                if max_overlap >= 4:
                    is_vision_model = True
                    mmproj = best_match

            if is_vision_model:
                if not mmproj:
                    mmproj = model_dir / "mmproj.gguf"

                if not mmproj.exists():
                    display.print(
                        "Error: Vision projector file (*mmproj*.gguf) not found."
                        " It must be in the same directory as the model.",
                    )

                    self.model_loading = False
                    self.release_lock()
                    return False

                if "paligemma" in model.lower():
                    if PaliGemmaChatHandler:
                        chat_handler = PaliGemmaChatHandler(clip_model_path=str(mmproj))
                    else:
                        display.print(
                            "Error: PaliGemmaChatHandler not found. Update llama-cpp-python."
                        )
                        self.model_loading = False
                        self.release_lock()
                        return False
                elif Llava15ChatHandler:
                    chat_handler = Llava15ChatHandler(clip_model_path=str(mmproj))
                else:
                    self.model_loading = False
                    self.release_lock()
                    return False

            if not LlamaCPP:
                self.model_loading = False
                self.release_lock()
                return False

            if chat_format != "auto":
                fmt = config.format
            else:
                fmt = None

            name = Path(model).name

            if config.mlock == "yes":
                mlock = True
            else:
                mlock = False

            display.to_bottom(tab_id)

            if args.model_feedback and not args.quiet:
                msg = f"Loading {name}"
                display.print(utils.emoji_text(msg, "loading"), tab_id=tab_id)

            app.update()

            self.model = LlamaCPP(
                model_path=model,
                n_ctx=config.context,
                n_batch=config.batch_size,
                n_ubatch=config.ubatch_size,
                n_threads=config.threads,
                n_gpu_layers=config.gpu_layers,
                main_gpu=config.main_gpu,
                tensor_split=self.tensor_split(),
                use_mlock=mlock,
                chat_format=fmt,
                chat_handler=chat_handler,
                logits_all=logits_all,
                verbose=args.verbose,
            )
        except BaseException as e:
            utils.error(e)
            display.print("Error: Model failed to load.")
            self.clear_model()
            self.release_lock()
            return False

        self.model_loading = False
        self.loaded_model = model
        self.loaded_format = chat_format
        self.loaded_provider = "local"
        self.loaded_type = "local"
        self.after_load(now, quiet=quiet)
        self.release_lock()
        return True

    def after_load(self, start_date: float, quiet: bool = False) -> None:
        from .system import system

        self.update_icon()

        if args.model_feedback and (not args.quiet) and (not quiet):
            if self.loaded_type == "local":
                text = utils.emoji_text("Model loaded", "local")
                msg, _ = utils.check_time(text, start_date)
                display.print(msg)
            elif self.loaded_type == "remote":
                msg = f"{self.get_model()} is ready to use"
                display.print(utils.emoji_text(msg, "remote"))

        if args.system_auto_hide:
            system.check_auto_hide()

    def is_loading(self) -> bool:
        return self.model_loading or self.stream_loading

    def is_busy(self) -> bool:
        return self.streaming or self.is_loading()

    def stop_stream(self, tab_id: str | None = None) -> None:
        if tab_id is None:
            tab_id = display.current_tab

        event = self.stop_events.get(tab_id)

        if event is not None:
            event.set()

        thread = self.stream_threads.get(tab_id)

        if thread and thread.is_alive():
            thread.join(timeout=self.stop_stream_timeout)

            if args.model_feedback and (not args.quiet):
                display.print("< Interrupted >")

            app.on_stop_requested()

    def stop_all_streams(self) -> None:
        for event in self.stop_events.values():
            event.set()

        for thread in self.stream_threads.values():
            if thread and thread.is_alive():
                thread.join(timeout=self.stop_stream_timeout)

        if self.stream_threads and args.model_feedback and (not args.quiet):
            display.print("< Interrupted >")
            app.on_stop_requested()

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
                "Limit: Max items reached. Make a new tab or clear the conversation.",
                tab_id=tab_id,
            )

            return

        is_remote = self.is_remote_model()

        if is_remote:
            model_name = self.get_model()

            if self.model_is_gpt(model_name):
                self.read_openai_key()

                if not self.openai_key:
                    display.print(self.openai_key_error, tab_id=tab_id)
                    return

                os.environ["OPENAI_API_KEY"] = self.openai_key
            elif self.model_is_gemini(model_name):
                self.read_google_key()

                if not self.google_key:
                    display.print(self.google_key_error, tab_id=tab_id)
                    return

                os.environ["GOOGLE_API_KEY"] = self.google_key
            elif self.model_is_claude(model_name):
                self.read_anthropic_key()

                if not self.anthropic_key:
                    display.print(self.anthropic_key_error, tab_id=tab_id)
                    return

                os.environ["ANTHROPIC_API_KEY"] = self.anthropic_key
            elif self.model_is_kimi(model_name):
                self.read_moonshot_key()

                if not self.moonshot_key:
                    display.print(self.moonshot_key_error, tab_id=tab_id)
                    return

                os.environ["MOONSHOT_API_KEY"] = self.moonshot_key
        else:
            if not self.loaded_model:
                self.load(prompt, tab_id)
                return

        self.stop_stream(tab_id)
        stop_event = threading.Event()
        self.stop_events[tab_id] = stop_event

        def wrapper(prompt: PromptArg, tab_id: str, event: threading.Event) -> None:
            self.streaming_tabs.add(tab_id)
            app.root.after(0, app.do_checks)

            try:
                self.do_stream(prompt, tab_id, event)
            finally:

                def finalize(t_id: str = tab_id) -> None:
                    self.streaming_tabs.discard(t_id)
                    self.stream_threads.pop(t_id, None)
                    self.stop_events.pop(t_id, None)
                    display.stream_ended(t_id)
                    app.on_stream_ended(t_id)

                app.root.after(0, finalize)

        thread = threading.Thread(target=lambda: wrapper(prompt, tab_id, stop_event))
        self.stream_threads[tab_id] = thread
        thread.daemon = True
        thread.start()

    def prepare_stream(
        self,
        prompt: PromptArg,
        tab_id: str,
    ) -> tuple[list[dict[str, str]], Item] | None:
        prompt_text = prompt.get("text", "").strip()
        prompt_files = prompt.get("files", [])
        prompt_user = prompt.get("user", "").strip()
        no_history = prompt.get("no_history", False)
        history_cutoff = prompt.get("history_cutoff", -1)
        internal = prompt.get("internal", None)
        original_files = prompt_files

        for pf in prompt_files:
            if pf.lower().startswith("tab:"):
                continue

            if (not utils.is_url(pf)) and (not Path(pf).exists()):
                display.print(f"Error: File not found: {pf}")
                return None

        prompt_text = self.limit_tokens(prompt_text)
        original_text = prompt_text

        if (not prompt_text) and (not prompt_files):
            return None

        if not self.loaded_model and not self.is_remote_model():
            utils.msg("Model not loaded")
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

        if self.is_remote_model():
            log_dict["model"] = utils.last_slash(self.get_model())
        else:
            log_dict["model"] = utils.last_slash(self.loaded_model)

        log_dict["seed"] = config.seed
        log_dict["history"] = config.history
        log_dict["max_tokens"] = config.max_tokens
        log_dict["temperature"] = config.temperature
        log_dict["format"] = config.format
        log_dict["internal"] = internal

        # Temporary
        log_dict["ai"] = ""
        log_dict["duration"] = 0
        log_dict["tokens_per_second"] = 0

        messages: list[dict[str, Any]] = []

        if config.system:
            system = self.get_system(prompt_text)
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

                for key in ["user", "ai"]:
                    if key == "user":
                        content = user_value
                    elif key == "ai":
                        content = ai_value
                    else:
                        continue

                    if key == "user":
                        content = utils.replace_keywords(content)
                        role = "user"
                    elif key == "ai":
                        role = "assistant"
                    else:
                        continue

                    messages.append({"role": role, "content": content})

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

            if pf.lower().startswith("tab:"):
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

        for tbf in tab_files:
            ref_tab_id = tbf.split(":", 1)[1].strip()

            if not ref_tab_id:
                continue

            ref_tabconvo = display.get_tab_convo(ref_tab_id)

            if ref_tabconvo and ref_tabconvo.convo:
                tb_items = ref_tabconvo.convo.items

                for rfi in tb_items:
                    messages.append({"role": "user", "content": rfi.user})
                    messages.append({"role": "assistant", "content": rfi.ai})

        for tf in text_files:
            file_text = self.read_file(tf)
            file_text = self.limit_tokens(file_text)

            if file_text:
                messages.append({"role": "user", "content": file_text})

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
        )

        display.prompt(
            "ai",
            text=args.thinking_text,
            tab_id=tab_id,
        )

        convo_item = tabconvo.convo.add(log_dict)
        display.stream_started(tab_id)
        return messages, convo_item

    def do_stream(
        self, prompt: PromptArg, tab_id: str, stop_event: threading.Event
    ) -> None:
        if args.debug:
            litellm._turn_on_debug()  # type: ignore

        prepared = self.prepare_stream(prompt, tab_id)

        if not prepared:
            return

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        files = prompt.get("files", [])

        if files:
            for f in files:
                filesctrl.add_file(f)

            if args.clear_files_on_submit:
                filecontrol.clear()

        now = utils.now()
        messages, convo_item = prepared
        self.stream_loading_tabs.add(tab_id)
        is_remote = self.is_remote_model()

        if not is_remote:
            self.lock.acquire()

        gen_config = self.get_gen_config(messages)
        output: ModelResponse | CustomStreamWrapper | Any | None = None

        if is_remote:
            try:
                output = completion(**gen_config, timeout=self.stream_timeout)
            except BaseException as e:
                utils.error(e)

                display.print(
                    "Error: Remote model failed to stream."
                    " You might not have access to this particular model,"
                    " not enough credits, invalid API key,"
                    " or there is no internet connection."
                )

                self.stream_loading_tabs.discard(tab_id)
                return
        elif not self.model:
            self.stream_loading_tabs.discard(tab_id)

            if not is_remote:
                self.release_lock()

            return
        else:
            try:
                output = self.model.create_chat_completion_openai_v1(**gen_config)  # type: ignore[attr-defined]
            except BaseException as e:
                utils.error(e)
                self.stream_loading_tabs.discard(tab_id)

                if not is_remote:
                    self.release_lock()
                return

        self.stream_loading_tabs.discard(tab_id)

        if stop_event.is_set():  # <-- local event
            if not is_remote:
                self.release_lock()
            return

        if not output:
            if not is_remote:
                self.release_lock()
            return

        try:
            if config.stream == "yes":
                ans, start_gen = self.process_stream(output, tab_id, stop_event)
            else:
                ans, start_gen = self.process_instant(output, tab_id, stop_event)
        except BaseException as e:
            utils.error(e)

            if not is_remote:
                self.release_lock()

            return

        res = self.clean_response(ans)
        now_2 = utils.now()

        if res:
            duration = now_2 - now
            convo_item.ai = res
            convo_item.duration = duration
            tps_duration = duration

            if start_gen > 0:
                stream_duration = now_2 - start_gen

                if stream_duration > 0.2:
                    tps_duration = stream_duration

            tokens_per_second = self.calculate_tokens_per_second(res, tps_duration)

            if tokens_per_second is not None:
                try:
                    convo_item.tokens_per_second = tokens_per_second
                except Exception:
                    pass

            tabconvo.convo.update()
            self.last_response = res

            if args.durations:
                word = utils.singular_or_plural(duration, "second", "seconds")
                display.print(f"Duration: {duration:.2f} {word}", tab_id=tab_id)

        self.stream_date = now_2

        if not is_remote:
            self.release_lock()

    def process_stream(
        self,
        output: ModelResponse | CustomStreamWrapper,
        tab_id: str,
        stop_event: threading.Event,
    ) -> tuple[str, float]:
        broken = False
        in_thinking_block = False
        in_literal_thinking_block = False
        first_content = False
        first_token_time = 0.0
        token_printed = False
        last_token = " "
        buffer_date = 0.0
        tokens: list[str] = []
        buffer: list[str] = []
        tool_calls_buffer: ToolCallsBuffer = {}
        has_tool_calls = False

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
                else:
                    continue

                for token in tokens_to_process:
                    if token:
                        if not first_content:
                            display.remove_last_ai(tab_id)
                            display.prompt("ai", tab_id=tab_id)
                            first_content = True
                            first_token_time = utils.now()

                        if token == "\n":
                            if not token_printed:
                                continue
                        elif token == " ":
                            if last_token == " ":
                                continue

                        last_token = token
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
                closing_tag = "\n</think>"
                add_token(closing_tag)
                buffer.append(closing_tag)

            if tool_calls_buffer and has_tool_calls:
                if not broken:
                    print_buffer()

                if not first_content:
                    desc = self.describe_tool_calls_from_buffer(tool_calls_buffer)

                    if not desc:
                        desc = "Using tools..."

                    display.remove_last_ai(tab_id)
                    display.prompt("ai", text=desc, tab_id=tab_id)

                tool_response = self.handle_tool_calls(tool_calls_buffer, tab_id)

                if tool_response:
                    if not first_content:
                        display.remove_last_ai(tab_id)
                        display.prompt("ai", tab_id=tab_id)

                    tokens.append(tool_response)

                    display.insert(
                        tool_response,
                        tab_id=tab_id,
                        to_bottom=args.auto_scroll,
                    )
                elif not first_content:
                    display.remove_last_ai(tab_id)

        except InternalServerError as e:
            utils.error(e)

            display.print(
                "Error: The model is overloaded. Please try again later.",
                tab_id=tab_id,
            )

            broken = True
        except NotFoundError as e:
            utils.error(e)

            display.print(
                "Error: The model was not found. Check the path.",
                tab_id=tab_id,
            )

            broken = True
        except RateLimitError as e:
            utils.error(e)

            display.print(
                "Error: Rate Limit or Quota exceeded.",
                tab_id=tab_id,
            )

            broken = True
        except Timeout as e:
            utils.error(e)

            display.print(
                "Error: The request timed out.",
                tab_id=tab_id,
            )

            broken = True
        except BaseException as e:
            utils.error(e)

            display.print(
                "Error: Something happened that might interrupt the request.",
                tab_id=tab_id,
            )

            broken = True

        if not broken:
            print_buffer()

        return "".join(tokens), first_token_time

    def process_instant(
        self,
        output: ModelResponse | Any | CustomStreamWrapper,
        tab_id: str,
        stop_event: threading.Event,
    ) -> tuple[str, float]:
        try:
            choices = getattr(output, "choices", None)

            if not choices or not choices[0]:
                return "", 0.0

            message = choices[0].message

            if hasattr(message, "tool_calls") and message.tool_calls:
                tool_messages = []
                assistant_tool_calls = []

                for tool_call in message.tool_calls:
                    fn_name = getattr(tool_call.function, "name", "")
                    fn_args_raw = getattr(tool_call.function, "arguments", None)
                    tool_call_id = getattr(tool_call, "id", "")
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
                            system = self.get_system(user_content)
                            messages.append({"role": "system", "content": system})

                        if user_content:
                            messages.append({"role": "user", "content": user_content})

                        messages.append(
                            {"role": "assistant", "tool_calls": assistant_tool_calls}
                        )

                        messages.extend(tool_messages)

                        original_question = (
                            user_content if user_content else "the user's question"
                        )

                        has_web_search = any(
                            tc.get("name") == "web_search" for tc in tool_messages
                        )

                        if has_web_search:
                            follow_up_prompt = (
                                f"Based on the web search results provided above, please provide a comprehensive and detailed "
                                f'answer to this question: "{original_question}"\n\nUse the specific information, facts, '
                                f"and details from the search results to give an accurate, informative, and up-to-date response. "
                                f"Include relevant details, dates, numbers, and context from the search results in your answer."
                            )
                        else:
                            follow_up_prompt = f'Here are the results from the tool execution. Please use them to answer the user\'s request: "{original_question}"'

                        messages.append(
                            {
                                "role": "user",
                                "content": follow_up_prompt,
                            }
                        )

                        gen_config = self.get_gen_config(messages)

                        if "tools" in gen_config:
                            del gen_config["tools"]

                        if "tool_choice" in gen_config:
                            del gen_config["tool_choice"]

                        if self.is_remote_model():
                            follow_up = completion(
                                **gen_config, timeout=self.tools_timeout
                            )
                        elif self.model:
                            local_gen_config = gen_config.copy()

                            if "model" in local_gen_config:
                                del local_gen_config["model"]

                            follow_up = self.model.create_chat_completion_openai_v1(  # type: ignore[attr-defined]
                                **local_gen_config
                            )
                        else:
                            return "", 0.0

                        choices = getattr(follow_up, "choices", None)

                        if not choices or not choices[0]:
                            return "", 0.0

                        if choices and choices[0].message.content:
                            response = choices[0].message.content.strip()
                            display.remove_last_ai(tab_id)
                            display.prompt("ai", tab_id=tab_id)
                            display.insert(response, tab_id=tab_id)
                            return str(response), 0.0

                return "", 0.0

            response = message.content.strip()
            response = utils.clean_lines(response)

            if response:
                display.remove_last_ai(tab_id)
                display.prompt("ai", tab_id=tab_id)
                display.insert(response, tab_id=tab_id)
                return str(response), 0.0
        except BaseException as e:
            utils.error(e)

        return "", 0.0

    def generate_image(self, prompt: str | None, tab_id: str | None = None) -> None:
        if not prompt:
            return

        if not prompt.strip():
            return

        if not tab_id:
            tab_id = display.current_tab

        if self.model_is_gemini(args.image_model):
            if not self.load_google(tab_id, quiet=True):
                return
        elif self.model_is_claude(args.image_model):
            if not self.load_anthropic(tab_id, quiet=True):
                return
        elif not self.load_openai(tab_id, quiet=True):
            return

        self.stop_stream(tab_id)
        stop_event = threading.Event()
        self.stop_events[tab_id] = stop_event

        def wrapper(prompt: str, tab_id: str, event: threading.Event) -> None:
            self.streaming_tabs.add(tab_id)
            app.do_checks()

            try:
                self.do_generate_image(prompt, tab_id)
            finally:
                self.streaming_tabs.discard(tab_id)
                self.stream_threads.pop(tab_id, None)
                self.stop_events.pop(tab_id, None)
                display.stream_ended(tab_id)
                app.on_stream_ended(tab_id)

        thread = threading.Thread(target=lambda: wrapper(prompt, tab_id, stop_event))
        self.stream_threads[tab_id] = thread
        thread.daemon = True
        thread.start()

    def do_generate_image(self, prompt: str, tab_id: str) -> None:
        prompt = prompt[: args.image_prompt_max].strip()

        try:
            display.stream_started(tab_id)
            display.prompt("user", text=prompt, tab_id=tab_id, original=prompt)
            display.prompt("ai", text=args.generating_text, tab_id=tab_id)
            time_start = utils.now()

            response = image_generation(
                n=1,
                prompt=prompt,
                size=args.image_size,
                model=args.image_model,
                quality=args.image_quality,
            )

            if not response or not response.data or not response.data[0]:
                return

            img_obj = response.data[0]
            b64_json = getattr(img_obj, "b64_json", None)

            if not b64_json:
                display.print("Error: No image data received.")
                return

            img_path = self.save_image(b64_json)
            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo:
                return

            time_end = utils.now()
            time_diff = time_end - time_start
            display.remove_last_ai(tab_id)
            display.prompt("ai", text=img_path, tab_id=tab_id)

            log_dict: dict[str, Any] = {}
            log_dict["user"] = prompt
            log_dict["ai"] = img_path
            log_dict["date"] = time_end
            log_dict["duration"] = time_diff
            log_dict["model"] = args.image_model
            log_dict["seed"] = config.seed
            log_dict["history"] = config.history
            log_dict["max_tokens"] = config.max_tokens
            log_dict["temperature"] = config.temperature
            log_dict["format"] = config.format
            log_dict["files"] = []

            tabconvo.convo.add(log_dict)
            tabconvo.convo.update()
        except BaseException as e:
            display.print("Error generating the image.")
            utils.error(e)

    def load_or_unload(self) -> None:
        if self.model_loading:
            return

        if self.loaded_model:
            self.unload(True)
        else:
            self.load()

    def update_icon(self) -> None:
        from .widgets import widgets

        if not app.exists():
            return

        icon = widgets.model_icon
        tooltip = widgets.model_icon_tooltip
        text = ""

        if not self.loaded_model:
            if args.emojis:
                text = utils.get_emoji("unloaded")
            else:
                text = "Not Loaded"

            self.icon_text = tips["model_unloaded"]
        elif (
            self.model_is_gpt(self.loaded_model)
            or self.model_is_gemini(self.loaded_model)
            or self.model_is_claude(self.loaded_model)
            or self.model_is_kimi(self.loaded_model)
        ):
            if args.emojis:
                text = utils.get_emoji("remote")
            else:
                text = "Remote"

            self.icon_text = tips["model_remote"]
        else:
            if args.emojis:
                text = utils.get_emoji("local")
            else:
                text = "Local"

            self.icon_text = tips["model_local"]

        icon.configure(text=text)
        tooltip.set_text(self.icon_text)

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
        if self.lock.locked():
            self.lock.release()

    def read_file(self, path: str) -> str:
        text = ""

        if utils.is_url(path):
            try:
                response = requests.get(path, timeout=self.read_file_timeout)

                if response.status_code == 200:
                    text = str(response.text)
            except BaseException as e:
                utils.error(e)
        else:
            try:
                text = filesctrl.read(Path(path))
            except BaseException as e:
                utils.error(e)

        return text

    def calculate_tokens_per_second(self, text: str, duration: float) -> float | None:
        if (not text) or (duration <= 0):
            return None

        tokens = self.count_tokens(text)

        if not tokens:
            return None

        try:
            return round(tokens / duration, 2)
        except BaseException:
            return None

    def count_tokens(self, text: str) -> int | None:
        if not text:
            return None

        if self.model:
            try:
                token_ids = self.model.tokenize(text.encode("utf-8"))  # type: ignore[attr-defined]

                return len(token_ids)
            except BaseException:
                pass

        try:
            model_name = self.get_model() if self.is_remote_model() else self.loaded_model

            if not model_name:
                model_name = "gpt-3.5-turbo"

            encoder = tiktoken.encoding_for_model(model_name)
            return len(encoder.encode(text))
        except BaseException:
            pass

        try:
            return len(text.split())
        except BaseException:
            return None

    def limit_tokens(self, text: str) -> str:
        if not args.limit_tokens:
            return text

        if not self.model:
            return text

        if config.max_tokens <= 0:
            return text

        try:
            max_tokens = int(config.max_tokens * config.token_limit)
            encoded = text.encode("utf-8")
            tokens = self.model.tokenize(encoded)  # type: ignore[attr-defined]
            bytes = self.model.detokenize(tokens[:max_tokens])  # type: ignore[attr-defined]
            return str(bytes.decode("utf-8")).strip()
        except BaseException as e:
            utils.error(e)
            return text

    def show_name(self) -> None:
        from .widgets import widgets
        from .dialogs import Dialog

        model_ = self.loaded_model

        if not model_:
            model_ = widgets.model.get()

        if not model_:
            return

        model_ = utils.split_long(model_)
        Dialog.show_message(model_)

    def get_stop_list(self) -> list[str] | None:
        stop_list = config.stop.split(";;") if config.stop else None

        if stop_list:
            stop_list = [item.strip() for item in stop_list]

        return stop_list

    def start_auto_unload(self) -> None:
        if args.auto_unload < 1:
            return

        m = utils.singular_or_plural(args.auto_unload, "min", "mins")

        if not args.quiet:
            utils.msg(f"Model will auto-unload in {args.auto_unload} {m}")

        thread = threading.Thread(target=lambda: self.auto_unload_loop())
        thread.daemon = True
        thread.start()

    def auto_unload_loop(self) -> None:
        utils.sleep(10)

        while True:
            if self.loaded_model and self.stream_date:
                seconds = utils.now() - self.stream_date
                minutes = seconds / 60

                if minutes >= args.auto_unload:
                    self.unload()

            utils.sleep(10)

    def no_llama_error(self) -> None:
        msg = "Error: llama.cpp support is not enabled. A library must be installed to use local models. Check the documentation."
        display.print(msg)

    def long_url(self, text: str) -> bool:
        if " " in text:
            return False

        if utils.is_url(text):
            if len(text) > 100:
                return True

        return False

    def get_model(self) -> str:
        return variables.replace_variables(config.model)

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

    def handle_tool_calls(self, tool_calls_buffer: ToolCallsBuffer, tab_id: str) -> str:
        try:
            tool_calls = []
            tool_messages = []

            for tool_call_data in tool_calls_buffer.values():
                if not tool_call_data["function"]["name"]:
                    continue

                fn_name = tool_call_data["function"]["name"]
                fn_args_str = tool_call_data["function"]["arguments"]
                tool_call_id = tool_call_data["id"]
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

                    # toolfunc is guaranteed to be callable here due to the check above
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

            if not tool_messages:
                return ""

            # Don't feed image base64 back into the LLM context
            # Just return the image markdown directly to be rendered
            if (
                len(tool_calls) == 1
                and tool_calls[0]["function"]["name"] == "generate_image"
            ):
                return str(tool_messages[0]["content"])

            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo or not tabconvo.convo.items:
                return ""

            messages: list[dict[str, Any]] = []
            last_item = tabconvo.convo.items[-1]
            user_content = getattr(last_item, "user", "")

            if config.system:
                system = self.get_system(user_content)
                messages.append({"role": "system", "content": system})

            if config.memory_tool == "yes":
                try:
                    memories = self.memory_list_files()

                    memory_block = {
                        "role": "user",
                        "content": f"Current memory files status: {json.dumps(memories, indent=2)}",
                        "cache_control": {"type": "ephemeral"},
                    }

                    messages.append(memory_block)
                except Exception:
                    pass

            if user_content:
                messages.append({"role": "user", "content": user_content})

            messages.append({"role": "assistant", "tool_calls": tool_calls})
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
                    f"Include relevant details, dates, numbers, and context from the search results in your answer."
                    f"Do not do another web search."
                )
            else:
                follow_up_prompt = f'Here are the results from the tool execution. Please use them to answer the user\'s request: "{original_question}"'

            messages.append(
                {
                    "role": "user",
                    "content": follow_up_prompt,
                }
            )

            gen_config = self.get_gen_config(messages)
            gen_config["stream"] = False

            if "tools" in gen_config:
                del gen_config["tools"]

            if "tool_choice" in gen_config:
                del gen_config["tool_choice"]

            if self.is_remote_model():
                response = completion(**gen_config, timeout=self.tools_timeout)
            elif self.model:
                local_gen_config = gen_config.copy()
                del local_gen_config["model"]

                response = self.model.create_chat_completion_openai_v1(  # type: ignore[attr-defined]
                    **local_gen_config
                )
            else:
                return "\n\nError: No model available"

            choices = getattr(response, "choices", None)

            if not choices or not choices[0]:
                return "\n\nError: No choices in response"

            message = choices[0].message
            content = message.content

            # Check if the model is trying to chain another tool call
            if hasattr(message, "tool_calls") and message.tool_calls:
                # Recursive / chained tool calls logic could go here
                # For now, we return a message indicating the tool ran, to prevent the error
                return f"\n\n(Tool execution successful. The model attempted to run subsequent tools, which is not yet supported in this block. Tool attempted: {message.tool_calls[0].function.name})"

            if choices and content:
                return str(content)

            # Fallback if content is empty but no error occurred
            return "\n\n(Tool execution successful, but the model provided no text response.)"
        except Exception as e:
            utils.error(e)
            return f"\n\nError handling tool calls: {e}"

    def is_remote_model(self) -> bool:
        return (
            self.model_is_gpt(self.get_model())
            or self.model_is_gemini(self.get_model())
            or self.model_is_claude(self.get_model())
            or self.model_is_kimi(self.get_model())
        )

    def get_gen_config(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        gen_config = {
            "messages": messages,
            "stream": config.stream == "yes",
            "temperature": config.temperature,
            "top_p": config.top_p,
            "seed": config.seed,
            "stop": self.get_stop_list(),
        }

        model = self.get_model()

        if self.model_is_gpt(model):
            del gen_config["stop"]
            del gen_config["top_p"]

        gen_config["tool_choice"] = "auto"
        tools: list[Any] = []

        if config.search_tool == "yes":
            tools.extend(self.search_tool_def)

        if config.image_tool == "yes":
            tools.extend(self.image_tool_def)

        if config.memory_tool == "yes":
            tools.append(self.memory_tool_def)

        if tools:
            gen_config["tools"] = tools
        else:
            del gen_config["tool_choice"]

        if self.is_remote_model():
            provider = ""

            if self.model_is_gpt(model):
                provider = "openai"
            elif self.model_is_gemini(model):
                provider = "gemini"
            elif self.model_is_claude(model):
                provider = "anthropic"
            elif self.model_is_kimi(model):
                provider = "moonshot"
            else:
                provider = self.loaded_provider

            gen_config["model"] = f"{provider}/{model}"
        else:
            gen_config["model"] = model

        if self.model_is_kimi(model):
            del gen_config["temperature"]

        return gen_config

    def prompt(self, text: str, tab_id: str | None = None) -> None:
        self.stream({"text": text}, tab_id=tab_id)

    def tensor_split(self) -> list[float] | None:
        if config.num_gpus <= 0:
            return None

        return [1.0] * config.num_gpus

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

    def get_system(self, text: str) -> str:
        frags = fragments.get_fragments(text)
        items = [config.system, *frags]
        return "\n\n".join(utils.replace_keywords(x) for x in items)

    def tool_generate_image(self, prompt: str) -> str:
        try:
            response = litellm.image_generation(
                n=1,
                prompt=prompt[: args.image_prompt_max].strip(),
                size=args.image_size,
                model=args.image_model,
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
            utils.msg(f"Image: {img_path}")
            img_path.write_bytes(base64.b64decode(b64_json))
            return str(img_path)
        except:
            return ""


model = Model()
