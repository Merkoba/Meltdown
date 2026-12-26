from __future__ import annotations

# Standard
import os

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

import io
import queue
import base64
import threading
from pathlib import Path
from typing import Any, cast

# Libraries
import time
import requests  # type: ignore
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

# Modules
from .app import app
from .args import args
from .config import config
from .display import display
from .utils import utils
from .files import files as filesctrl
from .session import Item
from .variables import variables
from .tools import ToolHandler
from .streaming import StreamHandler
from .job import Job


class Models:
    def stream(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.stream(*args, **kwargs)

    def stop_stream(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.stop_stream(*args, **kwargs)

    def simulate_stream(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.simulate_stream(*args, **kwargs)

    def prompt(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.prompt(*args, **kwargs)

    def get_gen_config(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.get_gen_config(*args, **kwargs)

    def fix_text(self, *args: Any, **kwargs: Any) -> Any:
        return self.stream_handler.fix_text(*args, **kwargs)

    def execute_tool_call(self, *args: Any, **kwargs: Any) -> Any:
        return self.tools.execute_tool_call(*args, **kwargs)

    def __init__(self) -> None:
        self.mode = None
        self.lock = threading.RLock()
        self.stop_events: dict[str, threading.Event] = {}
        self.stream_threads: dict[str, threading.Thread] = {}
        self.generator_queues: dict[str, queue.Queue[str | None]] = {}
        self.streaming_tabs: set[str] = set()
        self.stream_loading_tabs: set[str] = set()
        self.load_thread = threading.Thread()
        self.stream_date = 0.0
        self.last_response = ""
        self.tab_responses: dict[str, str] = {}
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
        self.script_creation_timestamps: list[float] = []
        self.debug_stream_count = 0
        self.debug_process_stream_count = 0
        self.debug_tool_call_count = 0
        self.debug_tool_execution_count = 0
        self.debug_follow_up_stream_count = 0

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
            ("kimi-k2.7-code", "Kimi K2.7 Code"),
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
        self.tools = ToolHandler(self)
        self.stream_handler = StreamHandler(self)
        self.tools.setup_tools()
        self.patch_litellm()

        self.title_prompt = (
            "You are a strict tab title generator for a chat interface. "
            "Your ONLY task is to generate a concise label for the user's input.\n\n"
            "STRICT RULES:\n"
            "- Output ONLY plain alphanumeric text.\n"
            "- Maximum length is 5 words.\n"
            "- Use the exact same language as the user's input.\n"
            "- Focus strictly on the core subject or question asked.\n"
            "- Do not answer questions; only label them.\n"
            "- Never use markdown, quotes, formatting, or punctuation.\n\n"
            "Example Input: Why is the sky blue and how does light scatter?\n"
            "Example Output: Sky Color and Light Scattering"
        )

    def get_generator_output(self, tab_id: str) -> Any:
        q = self.generator_queues.setdefault(tab_id, queue.Queue())

        class Delta:
            def __init__(self, content: str) -> None:
                self.content = content
                self.tool_calls = None
                self.reasoning_content = None

        class Choice:
            def __init__(self, delta: Any) -> None:
                self.delta = delta
                self.finish_reason = None

        class Chunk:
            def __init__(self, choices: list[Any]) -> None:
                self.model = "Generator"
                self.choices = choices

        first = True

        while True:
            chunk_text = q.get()

            if chunk_text is None:
                break

            if first:
                first = False
                ui_ready = threading.Event()
                app.root.after(50, ui_ready.set)
                ui_ready.wait()

            yield Chunk([Choice(Delta(chunk_text))])

    def end_generator(self, tab_id: str) -> None:
        """Release a generator stream that is waiting for more text from a script."""
        with self.lock:
            q = self.generator_queues.pop(tab_id, None)

        # The stream thread blocks on this queue and can't see the stop
        # event, the end marker is the only thing that wakes it up.
        if q:
            q.put(None)

    def debug_print(self, message: str) -> None:
        if not args.debug:
            return

        utils.msg(f"[debug] {message}")

    def next_debug_count(self, name: str) -> int:
        with self.lock:
            if name == "stream":
                self.debug_stream_count += 1
                return self.debug_stream_count

            if name == "process_stream":
                self.debug_process_stream_count += 1
                return self.debug_process_stream_count

            if name == "tool_call":
                self.debug_tool_call_count += 1
                return self.debug_tool_call_count

            if name == "tool_execution":
                self.debug_tool_execution_count += 1
                return self.debug_tool_execution_count

            if name == "follow_up_stream":
                self.debug_follow_up_stream_count += 1
                return self.debug_follow_up_stream_count

            return 0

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
            filesctrl.write_private(key_path, key)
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

        if args.image_model and (config.image_tool == "yes"):
            self.get_api_keys(job, args.image_model)

        prepared = self.stream_handler.prepare_stream(job)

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
                self.stream_handler.do_stream(job, event, prep_data)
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
                        display.stream_ended(t_id, job=job)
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

    def generate_image(
        self,
        prompt: str | None,
        tab_id: str | None = None,
        files: list[str] | None = None,
    ) -> None:
        from .filecontrol import filecontrol

        if not prompt:
            return

        if not prompt.strip():
            return

        if not tab_id:
            tab_id = display.current_tab

        files = list(files) if files else []

        for f in files:
            if utils.is_tab_page(f):
                continue

            if (not utils.is_url(f)) and (not Path(f).exists()):
                display.print(f"{app.lang('file_not_found')}: {f}")
                return

        model = args.image_model
        job = Job(tab_id, {"text": prompt, "files": files}, model)
        job.is_image = True
        self.stop_stream(job.tab_id, restarting=True)

        if files:
            for f in utils.flatten_list(files):
                filesctrl.add_file(f)

            if args.clear_files_on_submit:
                filecontrol.clear()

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

        litellm.suppress_debug_info = not args.debug_litellm
        prompt = job.prompt.get("text", "")
        tab_id = job.tab_id
        image_files = [f for f in job.files if self.is_image_file(f)]

        # This runs in a worker thread. Everything that touches the widgets or
        # the session goes through the Tk main loop: saving the session from
        # here could overlap a save on the main thread, and both write the
        # same temp file.
        def show_start() -> None:
            display.stream_started(tab_id)

            display.prompt(
                "user",
                text=prompt,
                tab_id=tab_id,
                original=prompt,
                files=job.files,
                model=job.model,
                to_bottom=job.scroll,
            )

            display.prompt(
                "ai",
                text=args.generating_text,
                tab_id=tab_id,
                model=job.model,
                to_bottom=job.scroll,
            )

        def show_result(img_path: str, time_end: float, time_diff: float) -> None:
            # Stopped, or the tab was closed, while this was waiting to run
            if event.is_set():
                return

            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo:
                return

            display.remove_last_ai(tab_id)

            if args.link_images:
                display.prompt(
                    "ai",
                    text=img_path,
                    tab_id=tab_id,
                    model=job.model,
                    to_bottom=job.scroll,
                )
            else:
                display.prompt(
                    "ai",
                    text=app.lang("image_created"),
                    tab_id=tab_id,
                    model=job.model,
                    to_bottom=job.scroll,
                )

            log_dict: dict[str, Any] = {}
            log_dict["user"] = prompt
            log_dict["ai"] = img_path
            log_dict["date"] = time_end
            log_dict["duration"] = time_diff
            log_dict["model"] = job.model
            log_dict["seed"] = job.seed
            log_dict["history"] = job.history
            log_dict["max_tokens"] = job.max_tokens
            log_dict["temperature"] = job.temperature
            log_dict["is_image"] = True
            log_dict["files"] = job.files
            tabconvo.convo.add(log_dict)
            tabconvo.convo.update()

        try:
            app.root.after(0, show_start)
            time_start = utils.now()
            model = self.get_litellm_model(job.model)
            img_path = self.litellm_image(model, prompt, image_files)

            if event.is_set():
                return

            if not img_path:
                self.image_error(tab_id, f"{app.lang('model_no_image')} ({model})")
                return

            time_end = utils.now()
            time_diff = time_end - time_start

            app.root.after(
                0,
                lambda: show_result(img_path, time_end, time_diff),
            )
        except BaseException as e:
            self.image_error(tab_id, f"{app.lang('model_image_error')} {e}")
            utils.error(e)

    def image_error(self, tab_id: str, text: str) -> None:
        def action() -> None:
            display.remove_last_ai(tab_id)
            display.print(text, tab_id=tab_id)

        app.root.after(0, action)

    def litellm_image(self, model: str, prompt: str, image_files: list[str]) -> str:
        import litellm

        if image_files:
            images = self.read_reference_images(image_files)

            response: Any = litellm.image_edit(
                n=1,
                image=cast(Any, images[0] if len(images) == 1 else images),
                prompt=prompt,
                size=args.image_size,
                model=model,
                quality=args.image_quality,
            )
        else:
            response = litellm.image_generation(
                n=1,
                prompt=prompt,
                size=args.image_size,
                model=model,
                quality=args.image_quality,
            )

        if (not response) or (not response.data) or (not response.data[0]):
            return ""

        img_obj = response.data[0]
        b64_json = getattr(img_obj, "b64_json", None)
        img_url = getattr(img_obj, "url", None)

        if b64_json:
            return self.save_image(b64_json)

        if img_url:
            return self.save_image_url(img_url)

        return ""

    def patch_litellm(self) -> None:
        try:
            from litellm.llms.openrouter.image_edit.transformation import (
                OpenRouterImageEditConfig,
            )

            orig_transform = OpenRouterImageEditConfig.transform_image_edit_request

            def transform(
                config_self: Any,
                model: str,
                prompt: str | None,
                image: Any,
                image_edit_optional_request_params: dict[str, Any],
                litellm_params: Any,
                headers: dict[str, Any],
            ) -> tuple[dict[str, Any], Any]:
                body, files = orig_transform(
                    config_self,
                    model,
                    prompt,
                    image,
                    image_edit_optional_request_params,
                    litellm_params,
                    headers,
                )

                body["modalities"] = image_edit_optional_request_params.get(
                    "modalities", ["image"]
                )

                return body, files

            OpenRouterImageEditConfig.transform_image_edit_request = transform  # type: ignore[method-assign,assignment]
        except Exception as e:
            utils.error(e)

    def is_image_file(self, path: str) -> bool:
        if utils.is_tab_page(path):
            return False

        exts = (".png", ".jpg", ".jpeg", ".webp", ".gif")
        clean = path.lower().split("?")[0]
        return clean.endswith(exts)

    def get_image_mime(self, path: str) -> str:
        ext = Path(path.split("?")[0]).suffix.lower()

        if ext == ".png":
            return "image/png"

        if ext == ".gif":
            return "image/gif"

        if ext == ".webp":
            return "image/webp"

        return "image/jpeg"

    def read_reference_images(self, paths: list[str]) -> list[io.BytesIO]:
        images: list[io.BytesIO] = []

        for path in paths:
            name = Path(path.split("?")[0]).name or "image.png"

            if utils.is_url(path):
                response = requests.get(path, timeout=self.read_file_timeout)
                response.raise_for_status()
                data = response.content
            else:
                data = Path(path).read_bytes()

            buffer = io.BytesIO(data)
            buffer.name = name
            images.append(buffer)

        return images

    def save_image_url(self, url: str) -> str:
        from .paths import paths

        if url.startswith("data:") and ("," in url):
            return self.save_image(url.split(",", 1)[1])

        try:
            response = requests.get(url, timeout=self.read_file_timeout)
            response.raise_for_status()
            paths.images.mkdir(parents=True, exist_ok=True)
            img_path = paths.images / f"gen_{time.time_ns()}.png"
            img_path.write_bytes(response.content)
            return str(img_path)
        except Exception as e:
            utils.error(e)
            return ""

    def set_openai_key(self) -> None:
        from .dialogs import Dialog
        from .paths import paths

        def action(key: str) -> None:
            path = Path(paths.openai_key)

            if (not path.exists()) or not (path.is_file()):
                path.parent.mkdir(parents=True, exist_ok=True)
                Path.touch(paths.openai_key, exist_ok=True)

            filesctrl.write_private(path, key)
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

            filesctrl.write_private(path, key)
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

            filesctrl.write_private(path, key)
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

            filesctrl.write_private(path, key)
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

            filesctrl.write_private(path, key)
            self.read_openrouter_key()

        self.read_openrouter_key()

        Dialog.show_input(
            "OpenRouter API Key",
            lambda text: action(text),
            mode="password",
            value=self.openrouter_key,
        )

    def image_to_base64(self, path_str: str) -> str | None:
        path = Path(path_str)
        mime_type = self.get_image_mime(path_str)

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

    def get_litellm_model(self, model: str) -> str:
        if self.model_is_openrouter(model):
            return model

        provider = self.get_provider(model)
        return f"{provider}/{model}"


models = Models()
