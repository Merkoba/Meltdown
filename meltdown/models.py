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
from .tool_handlers import ToolsMixin
from .streaming import StreamingMixin
from .job import Job, PromptArg

class Models(ToolsMixin, StreamingMixin):
    def __init__(self) -> None:
        self.mode = None
        self.lock = threading.RLock()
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
        self.setup_tools()

    @property
    def streaming(self) -> bool:
        with self.lock:
            return len(self.streaming_tabs) > 0

    @property
    def stream_loading(self) -> bool:
        with self.lock:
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

    def get_api_keys(self, job: Job, model: str = "", show_error: bool = True) -> bool:
        tab_id = job.tab_id

        if not model:
            model = job.model

        if not model:
            return False

        if self.model_is_gpt(model):
            self.read_openai_key()

            if not self.openai_key:
                if show_error:
                    display.print(self.openai_key_error, tab_id=tab_id)

                return False

            os.environ["OPENAI_API_KEY"] = self.openai_key
        elif self.model_is_gemini(model):
            self.read_google_key()

            if not self.google_key:
                if show_error:
                    display.print(self.google_key_error, tab_id=tab_id)

                return False

            os.environ["GOOGLE_API_KEY"] = self.google_key
        elif self.model_is_claude(model):
            self.read_anthropic_key()

            if not self.anthropic_key:
                if show_error:
                    display.print(self.anthropic_key_error, tab_id=tab_id)

                return False

            os.environ["ANTHROPIC_API_KEY"] = self.anthropic_key
        elif self.model_is_kimi(model):
            self.read_moonshot_key()

            if not self.moonshot_key:
                if show_error:
                    display.print(self.moonshot_key_error, tab_id=tab_id)

                return False

            os.environ["MOONSHOT_API_KEY"] = self.moonshot_key
        elif self.model_is_openrouter(model):
            self.read_openrouter_key()

            if not self.openrouter_key:
                if show_error:
                    display.print(self.openrouter_key_error, tab_id=tab_id)

                return False

            os.environ["OPENROUTER_API_KEY"] = self.openrouter_key
        elif self.model_is_custom(model):
            pass

        return True

    def use_model(self, job: Job) -> None:
        self.stop_stream(job.tab_id, restarting=True)

        if not self.get_api_keys(job):
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        if args.image_model and config.image_tool == "yes":
            self.get_api_keys(job, args.image_model)

        prepared = self.prepare_stream(job)

        if not prepared:
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        stop_event = threading.Event()

        with self.lock:
            self.stop_events[job.tab_id] = stop_event

        def wrapper(
            job: Job,
            event: threading.Event,
            prep_data: tuple[list[dict[str, Any]], Item],
        ) -> None:
            with self.lock:
                self.streaming_tabs.add(job.tab_id)

            app.root.after(0, app.do_checks)

            try:
                self.do_stream(job, event, prep_data)
            finally:

                def finalize(
                    t_id: str = job.tab_id, e: threading.Event = event
                ) -> None:
                    with self.lock:
                        if self.stop_events.get(t_id) is not e:
                            return

                        self.streaming_tabs.discard(t_id)
                        self.stream_loading_tabs.discard(t_id)
                        self.stream_threads.pop(t_id, None)
                        self.stop_events.pop(t_id, None)

                    if display.get_tab(t_id):
                        display.stream_ended(t_id)
                        app.on_stream_ended(t_id)

                app.root.after(0, finalize)

        thread = threading.Thread(target=lambda: wrapper(job, stop_event, prepared))

        with self.lock:
            self.stream_threads[job.tab_id] = thread

        thread.daemon = True
        thread.start()

    def tools_not_supported(self, error: BaseException) -> bool:
        if type(error).__name__ == "UnsupportedParamsError":
            return True

        message = str(error).lower()

        unsupported = (
            "not supported",
            "does not support",
            "unsupported",
            "unknown parameter",
            "unrecognized parameter",
        )

        return "tool" in message and any(term in message for term in unsupported)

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
        self.stop_stream(job.tab_id, restarting=True)

        if not self.get_api_keys(job):
            display.stream_ended(job.tab_id)
            app.on_stream_ended(job.tab_id)
            return

        stop_event = threading.Event()

        with self.lock:
            self.stop_events[job.tab_id] = stop_event

        def wrapper(job: Job, event: threading.Event) -> None:
            with self.lock:
                self.streaming_tabs.add(job.tab_id)

            app.root.after(0, app.do_checks)

            try:
                self.do_generate_image(job, event)
            finally:

                def finalize(
                    t_id: str = job.tab_id, e: threading.Event = event
                ) -> None:
                    with self.lock:
                        if self.stop_events.get(t_id) is not e:
                            return

                        self.streaming_tabs.discard(t_id)
                        self.stream_loading_tabs.discard(t_id)
                        self.stream_threads.pop(t_id, None)
                        self.stop_events.pop(t_id, None)

                    if display.get_tab(t_id):
                        display.stream_ended(t_id)
                        app.on_stream_ended(t_id)

                app.root.after(0, finalize)

        thread = threading.Thread(target=lambda: wrapper(job, stop_event))

        with self.lock:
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
                            pages = []

                            for page in reader.pages:
                                page_text = page.extract_text()

                                if page_text:
                                    pages.append(page_text)

                            text = "\n".join(pages)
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
                        pages = []

                        for page in reader.pages:
                            page_text = page.extract_text()

                            if page_text:
                                pages.append(page_text)

                        text = "\n".join(pages)
                    except ImportError:
                        utils.error("pypdf is required to read PDF files")
                    except Exception as e:
                        utils.error(e)
                else:
                    text = filesctrl.read(Path(path))
            except BaseException as e:
                utils.error(e)

        return text

    def get_stop_list(self) -> list[str] | None:
        stop_list = config.stop.split(";;") if config.stop else None

        if stop_list:
            stop_list = [item.strip() for item in stop_list if item.strip()]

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

    def last_user_message(self, messages: list[dict[str, Any]]) -> str:
        for message in reversed(messages):
            if message.get("role") != "user":
                continue

            content = message.get("content", "")

            if isinstance(content, str):
                return content

            if isinstance(content, list):
                text_parts = []

                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        text = part.get("text", "")

                        if text:
                            text_parts.append(str(text))

                return "\n".join(text_parts)

        return ""

    def save_image(self, b64_json: str) -> str:
        from .paths import paths

        if not b64_json:
            return ""

        try:
            paths.images.mkdir(parents=True, exist_ok=True)
            img_path = paths.images / f"gen_{time.time_ns()}.png"
            image_data = base64.b64decode(b64_json, validate=True)
            img_path.write_bytes(image_data)
            return str(img_path)
        except Exception as e:
            utils.error(e)
            return ""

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
