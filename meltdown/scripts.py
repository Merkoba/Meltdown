from __future__ import annotations

# Standard
import os
import time
import venv
import json
import queue
import shlex
import shutil
import inspect
import tkinter as tk
import threading
import subprocess
from pathlib import Path
from typing import Any, ClassVar

# Modules
from .app import app
from .args import args
from .config import config
from .utils import utils
from .paths import paths
from .display import display
from .models import models
from .dialogs import Dialog, Commands
from .formats import formats
from .commands import commands
from .files import files
from .upload import upload
from .autoscroll import autoscroll
from .logs import logs
from .listfiles import listfiles
from .widgetutils import widgetutils


class MeltdownAPI:
    waiting_events: ClassVar[dict[str, threading.Event]] = {}

    @staticmethod
    def conversation(tab_id: str) -> Any:
        """Get the current conversation object"""
        tabconvo = display.get_tab_convo(tab_id)

        if (not tabconvo) or (not tabconvo.convo.items):
            return None

        return tabconvo.convo

    def __init__(self, app_instance: Any, name: str, argument: str = "") -> None:
        self.tab_id = display.current_tab
        self.name = name
        self.argument = argument

    def logs_dir(self) -> str:
        """Get the absolute path to the logs directory, suitable for storing text logs"""
        return str(paths.logs)

    def images_dir(self) -> str:
        """Get the absolute path to the images directory, suitable for saving generated images"""
        return str(paths.images)

    def documents_dir(self) -> str:
        """Get the absolute path to the documents directory, suitable for saving generated documents"""
        return str(paths.documents)

    def scripts_dir(self) -> str:
        """Get the absolute path to the scripts directory, suitable for saving generated scripts"""
        return str(paths.scripts)

    def stash_dir(self) -> str:
        """Get the absolute path to the stash directory, suitable for saving temporary files"""
        return str(paths.stash)

    def get_input(self, title: str = "Enter Text") -> str:
        """Show a dialog to get input from the user"""
        result_queue: queue.Queue[str] = queue.Queue()

        def action(res: str) -> None:
            result_queue.put(res)

        def cancel(res: Any = None) -> None:
            result_queue.put("")

        # Without these the script would wait forever when the
        # dialog is cancelled or dismissed instead of confirmed.
        def show_dialog() -> None:
            Dialog.show_input(title, action, cmd_cancel=cancel, on_hide=cancel)

        app.root.after(0, show_dialog)
        return str(result_queue.get())

    def prompt(
        self,
        text: str = "",
        files: list[str] | None = None,
        model: str | list[str] = "",
        system: str = "",
        parameters: str = "",
        characters: str = "",
        custom_tools: list[dict[str, str]] | None = None,
        custom_toolfuncs: dict[str, str] | None = None,
        background: bool = False,
        scroll: bool | None = None,
        scroll_anchor: bool | None = None,
        autoscroll: bool = False,
        show_prompt: bool = True,
        skip_history: bool = False,
        no_history: bool = False,
        title: str = "",
        prepend: str = "",
        append: str = "",
        name_ai: str = "",
        avatar_ai: str = "",
        portrait: str = "",
        generator: bool = False,
        history: int | None = None,
        history_items: list[dict[str, str]] | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
        seed: int | None = None,
    ) -> str:
        """Prompt a model and block until the stream finishes, returning the text
        Text is the prompt text to send to the model
        You can include files like [path1, path2, path3]
        You can define a specific model to use, or a list (first is primary, rest are fallbacks)
        You can define a specific system prompt to use
        You can define specific model parameters to use
        You can define the characters sheet to use
        You can include custom tool definitions and their functions
        You can use background=True to get inference in a quiet way that is not shown or logged
        You can use scroll=False to prevent the tab from scrolling on progress and on end
        You can use scroll_anchor=False to prevent the scroll anchor from stopping auto-scroll when reaching the top
        You can use autoscroll=True to activate autoscroll after the stream finishes
        You can use show_prompt=False to prevent the prompt from being shown
        You can use no_history=True to avoid using the conversation as context
        You can use title to set a title for the tab
        You can use prepend for text that is prepended to the prompt internally
        You can use append for text that is appended to the prompt internally
        You can use name_ai to set a custom AI name for the message
        You can use portrait to set a custom AI portrait for the message
        You can use generator to run the prompt as a text generator
        You can use history to set the number of messages to keep in history
        You can use history_items to inject custom history as a list of {"user": ..., "ai": ...} dicts
        You can use max_tokens to set the maximum number of tokens for the model
        You can use temperature to set the sampling temperature for the model
        You can use seed to set the random seed for the model
        You can use skip_history=True to create items that are not considered in the context
        """
        fallback_models: list[str] = []

        if isinstance(model, list):
            clean = [m for m in model if m]
            model = clean[0] if clean else ""
            fallback_models = clean[1:]

        if not model:
            if not config.models:
                return ""

            model = config.models[0]

        if generator:
            model = "Generator"

        if not files:
            files = []

        scroll = scroll if scroll is not None else args.auto_scroll

        scroll_anchor = (
            scroll_anchor if scroll_anchor is not None else args.auto_scroll_anchor
        )

        prompt_data: dict[str, Any] = {
            "text": text,
            "files": files,
            "model": model,
            "fallback_models": fallback_models,
            "system": system,
            "parameters": parameters,
            "characters": characters,
            "background": background,
            "title": title,
            "scroll": scroll,
            "scroll_anchor": scroll_anchor,
            "autoscroll": autoscroll,
            "show_prompt": show_prompt,
            "skip_history": skip_history,
            "no_history": no_history,
            "prepend": prepend,
            "append": append,
            "name_ai": name_ai,
            "avatar_ai": avatar_ai,
            "portrait": portrait,
            "generator": generator,
            "history": history,
            "history_items": history_items,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "seed": seed,
        }

        if custom_tools is not None:
            prompt_data["custom_tools"] = custom_tools

        if custom_toolfuncs is not None:
            prompt_data["custom_toolfuncs"] = custom_toolfuncs

        tab_id = self.tab_id
        event = threading.Event()
        MeltdownAPI.waiting_events[tab_id] = event

        if generator:
            models.generator_queues[tab_id] = queue.Queue()

        def start() -> None:
            models.stream(prompt_data, tab_id=tab_id)

            with models.lock:
                started = tab_id in models.stop_events

            # The stream can refuse to start (tab closed, item limit reached,
            # no models...) and then nothing would ever release the script.
            if not started:
                event.set()

        app.root.after(0, start)

        if generator:
            return ""

        event.wait()
        MeltdownAPI.waiting_events.pop(tab_id, None)

        if background:
            return models.tab_responses.pop(tab_id, "")

        tabconvo = display.get_tab_convo(tab_id)

        if tabconvo and tabconvo.convo.items:
            return tabconvo.convo.items[-1].ai

        return ""

    def generator_insert(self, text: str) -> None:
        """Insert text into a running generator response started with generator_start"""
        q = models.generator_queues.setdefault(self.tab_id, queue.Queue())
        q.put(text)

    def generator_end(self, background: bool = False) -> str:
        """End a running generator response started with generator_start and return the full text"""
        q = models.generator_queues.setdefault(self.tab_id, queue.Queue())
        q.put(None)
        tab_id = self.tab_id
        event = MeltdownAPI.waiting_events.get(tab_id)

        if event:
            event.wait()
            MeltdownAPI.waiting_events.pop(tab_id, None)

        if background:
            return models.tab_responses.pop(tab_id, "")

        tabconvo = display.get_tab_convo(tab_id)

        if tabconvo and tabconvo.convo.items:
            return tabconvo.convo.items[-1].ai

        return ""

    def make_image(self, prompt: str) -> str:
        """Generate an image from a prompt and return the response"""
        tab_id = self.tab_id
        event = threading.Event()
        MeltdownAPI.waiting_events[tab_id] = event
        app.root.after(0, lambda: models.generate_image(prompt, tab_id=tab_id))
        event.wait()
        MeltdownAPI.waiting_events.pop(tab_id, None)
        tabconvo = display.get_tab_convo(tab_id)

        if tabconvo and tabconvo.convo.items:
            return tabconvo.convo.items[-1].ai

        return ""

    def pick_file(self, initial_dir: str | None = None) -> str:
        """Pick a file to get its path
        You can optionally specify a starting directory with initial_dir
        """
        start_dir = str(Path(initial_dir).expanduser()) if initial_dir else None
        return app.pick_file(initial_dir=start_dir)

    def pick_files(self, initial_dir: str | None = None) -> list[str]:
        """Pick files to get their path
        You can optionally specify a starting directory with initial_dir
        """
        start_dir = str(Path(initial_dir).expanduser()) if initial_dir else None
        return app.pick_files(initial_dir=start_dir)

    def get_raw(self) -> str:
        """Get the conversation in raw format"""
        convo = self.conversation(self.tab_id)
        return formats.get_raw(convo) if convo else ""

    def get_text(self) -> str:
        """Get the conversation in text format"""
        convo = self.conversation(self.tab_id)
        return formats.get_text(convo) if convo else ""

    def get_markdown(self) -> str:
        """Get the conversation in markdown format"""
        convo = self.conversation(self.tab_id)
        return formats.get_markdown(convo) if convo else ""

    def get_json(self) -> str:
        """Get the conversation in json format"""
        convo = self.conversation(self.tab_id)
        return formats.get_json(convo) if convo else ""

    def command(self, cmd: str = "", argument: str | None = None) -> None:
        """Run any of the available commands synchronously"""
        if not cmd:
            return

        async_cmds = ["image"]

        if cmd in async_cmds:
            tab_id = self.tab_id
            event = threading.Event()
            MeltdownAPI.waiting_events[tab_id] = event

            def execute_async() -> None:
                commands.run(cmd, argument)

            app.root.after(0, execute_async)
            event.wait()
            MeltdownAPI.waiting_events.pop(tab_id, None)
            return

        event = threading.Event()

        def execute_command() -> None:
            commands.run(cmd, argument)
            app.root.after(50, event.set)

        app.root.after(0, execute_command)
        event.wait()

    def command_async(self, cmd: str = "", argument: str | None = None) -> None:
        """Run any of the available commands asynchronously"""
        if not cmd:
            return

        def execute_command() -> None:
            commands.run(cmd, argument)

        app.root.after(0, execute_command)

    def tempfile(self, text: str, extension: str = "txt") -> str:
        """Save a temporary file"""
        return str(app.save_temp_file(text, extension))

    def stash(self, text: str, extension: str = "txt") -> str:
        """Save a file to the stash"""
        return str(app.save_stash_file(text, extension))

    def sleep(self, ms: int = 0) -> None:
        """Sleep this amount of milliseconds before continuing"""
        if ms < 1:
            return

        event = threading.Event()

        def execute_command() -> None:
            event.set()

        app.root.after(ms, execute_command)
        event.wait()

    def print(self, text: str) -> None:
        """Print text to the user interface
        Use this for results or text that needs to be persistent
        """

        def execute() -> None:
            display.prompt(who="ai", text=text, tab_id=self.tab_id, force_format=True)
            tabconvo = display.get_tab_convo(self.tab_id)

            if tabconvo and not tabconvo.convo.id.startswith("ignore"):
                log_dict: dict[str, Any] = {}
                log_dict["date"] = utils.now()
                log_dict["ai"] = text
                log_dict["model"] = f"Script ({self.name}.py)"
                tabconvo.convo.add(log_dict)

        app.root.after(0, execute)

    def echo(self, text: str) -> None:
        """Print text to the user interface
        Use this for temporary or progress-related messages
        """
        app.root.after(0, lambda: display.print(text, self.tab_id, do_format=True))

    def get_config(self, key: str) -> str:
        """Get the value of a config"""
        return str(getattr(config, key))

    def get_arg(self, key: str) -> str:
        """Get the value of an argument"""
        return str(getattr(args, key))

    def choose(self, title: str, options: list[Any], docked: bool = True) -> Any | None:
        """Show a dialog with action buttons and execute the chosen option
        `options` should be a list of labels to present and their value
        If docked is True then the options appear at the bottom instead of as a modal
        It returns the selected option's value or None
        """
        result_queue: queue.Queue[Any] = queue.Queue()
        cmds = Commands()

        def make_action(action_val: Any) -> Any:
            def wrapper(ans: Any) -> None:
                result_queue.put(action_val)

            return wrapper

        for opt in options:
            cmds.add(opt[0], make_action(opt[1]))

        def on_hide() -> None:
            result_queue.put(None)

        def show_dialog() -> None:
            Dialog.show_dialog(title, cmds, on_hide=on_hide, docked=docked)

        app.root.after(0, show_dialog)
        return result_queue.get()

    def upload(
        self,
        title: str = "Upload",
        text: str = "",
        mode: str = "all",
        format_: str = "markdown",
        include_prompt: bool = True,
        include_thoughts: bool = False,
        silent: bool = False,
    ) -> dict[str, str]:
        """Upload text to Melt and get the URL and password
        If given text it will upload that directly else it uses the conversation
        mode can be 'all' or 'first' or 'last' in terms of messages
        format_ can  be 'markdown' or 'text' or 'json' or 'raw'
        include_prompt controls whether the user prompt is included
        include_thoughts controls whether the AI thoughts are included
        if silent is True then it will not show any dialogs or messages
        """
        result_queue: queue.Queue[dict[str, str]] = queue.Queue()

        def after(url: str, password: str, tab_id: str) -> None:
            if not silent:
                upload.after_upload(url, password, tab_id=self.tab_id)

            result_queue.put({"url": url, "password": password})

        def fail() -> None:
            result_queue.put({"url": "", "password": ""})

        if not text:
            text = upload.get_text(
                mode=mode,
                format_=format_,
                include_prompts=include_prompt,
                include_thoughts=include_thoughts,
                tab_id=self.tab_id,
            )

        if not text:
            return {"url": "", "password": ""}

        upload.upload_text(title, text, after, fail)
        return result_queue.get()

    def get_selected(self) -> str:
        """Get the selected text anywhere (defaults to current tab)"""
        from .output import Output

        return Output.get_selected()

    def set_clipboard(self, text: str) -> None:
        """Set the text to the clipboard"""
        utils.copy(text)

    def get_clipboard(self) -> str:
        """Get the text from the clipboard"""
        return utils.get_paste()

    def rename_tab(self, title: str) -> None:
        """Rename the script's tab"""
        app.root.after(
            0, lambda: display.do_rename_tab(self.tab_id, title, is_auto=False)
        )

    def new_tab(self, title: str, position: str = "end") -> None:
        """Create a new tab with the given title and position
        Position can be "start" or "end"
        """

        def action() -> None:
            old_id = self.tab_id

            if display.new_tab(title, position):
                self.tab_id = display.current_tab
                proc = scripts.running_scripts.get(old_id)

                if proc:
                    scripts.running_scripts.pop(old_id, None)
                    scripts.running_scripts[self.tab_id] = proc
                    sname = scripts.script_names.pop(old_id, "")

                    if sname:
                        scripts.script_names[self.tab_id] = sname

        app.root.after(0, action)

    def start_autoscroll(
        self,
        direction: str = "down",
        start_delay: int | None = None,
        delay: int | None = None,
        persistent: bool = False,
    ) -> None:
        """Start autoscroll in the script's tab
        Direction can be "up" or "down"
        Start delay is the time in milliseconds to wait before starting autoscroll
        Delay is the time in milliseconds between scroll steps
        If persistent is True, autoscroll will not stop when reaching boundaries or when scrolled
        """
        app.root.after(
            0,
            lambda: autoscroll.start(
                direction=direction,
                start_delay=start_delay,
                delay=delay,
                tab_id=self.tab_id,
                persistent=persistent,
            ),
        )

    def stop_autoscroll(self) -> None:
        """Stop autoscroll in the script's tab"""
        app.root.after(0, lambda: autoscroll.stop(tab_id=self.tab_id, force=True))

    def msgbox(self, title: str, text: str) -> None:
        """Show a message box with the given title and text"""
        result_queue: queue.Queue[bool] = queue.Queue()

        def action() -> None:
            Dialog.show_msgbox(
                title,
                text,
                cmd_ok=lambda ans: result_queue.put(True),
                on_hide=lambda: result_queue.put(True),
            )

        app.root.after(0, action)
        result_queue.get()

    def message(self, text: str) -> None:
        """Show a message dialog with the given text"""
        result_queue: queue.Queue[bool] = queue.Queue()

        def action() -> None:
            Dialog.show_message(
                text,
                cmd_ok=lambda ans: result_queue.put(True),
                on_hide=lambda: result_queue.put(True),
            )

        app.root.after(0, action)
        result_queue.get()

    def textbox(self, title: str = "Input Text", value: str = "") -> str:
        """Show a textbox with the given title and value
        This is used to get user input
        """
        result_queue: queue.Queue[str] = queue.Queue()

        def action() -> None:
            Dialog.show_textbox(
                "script_textbox",
                title,
                lambda ans: result_queue.put(ans["text"]),
                cmd_cancel=lambda ans: result_queue.put(""),
                value=value,
                on_hide=lambda: result_queue.put(""),
            )

        app.root.after(0, action)
        return str(result_queue.get())

    def fork(self, text: str = "") -> None:
        """Fork the current tab into a new tab"""
        app.root.after(0, lambda: display.fork_tab(self.tab_id, text=text))

    def make_promptlink(self, prompt: str, label: str) -> str:
        """Make a promptlink for the given text"""
        return utils.make_promptlink(prompt, label)

    def make_filelink(self, path: str, label: str) -> str:
        """Make a filelink for the given path and label"""
        return utils.make_filelink(path, label)

    def make_tablink(self, tab_id: str, label: str) -> str:
        """Make a tablink for the given tab_id and label"""
        return utils.make_tablink(tab_id, label)

    def make_commandlink(self, command: str, label: str) -> str:
        """Make a commandlink for the given command and label"""
        return utils.make_commandlink(command, label)

    def make_scriptlink(self, script_name: str, label: str) -> str:
        """Make a scriptlink for the given script_name and label"""
        return utils.make_scriptlink(script_name, label)

    def log(
        self, format_: str = "text", thoughts: str = "auto", silent: bool = False
    ) -> str:
        """Save a log file with the conversation and get its path"
        format_ can be text, markdown, or json
        thoughts can be auto, on, off, or toggle
        If silent is True then it will not show feedback
        """
        saved_paths = []

        if format_ == "text":
            saved_paths = logs.to_text(
                tab_id=self.tab_id, thoughts=thoughts, silent=silent
            )
        elif format_ == "markdown":
            saved_paths = logs.to_markdown(
                tab_id=self.tab_id, thoughts=thoughts, silent=silent
            )
        elif format_ == "json":
            saved_paths = logs.to_json(
                tab_id=self.tab_id, thoughts=thoughts, silent=silent
            )

        return saved_paths[0] if saved_paths else ""

    def clear(self) -> None:
        """Clear the conversation in the script's tab"""
        app.root.after(0, lambda: display.clear(self.tab_id, force=True))


class Scripts:
    skip_dirs: ClassVar[set[str]] = {
        "venv",
        ".venv",
        "__pycache__",
        ".git",
        "node_modules",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
    }

    def __init__(self) -> None:
        self.running_scripts: dict[str, Any] = {}
        self.script_names: dict[str, str] = {}
        self.detected_scripts: list[str] = []
        self.detected_scripts_time = 0.0
        self.detected_scripts_ttl = 3.0
        self.proxy_path: Path | None = None

    def get_script_dirs(self) -> list[Path]:
        """Return all directories searched for scripts in priority order."""
        folders: list[Path] = []
        user_scripts = getattr(paths, "scripts", None)

        if user_scripts:
            folders.append(user_scripts)

        folders.append(Path(".scripts"))
        folders.append(Path(app.here, "scripts"))
        return folders

    def clear_detected_cache(self) -> None:
        """Invalidate the cached list of detected script names."""
        self.detected_scripts = []
        self.detected_scripts_time = 0.0

    def should_skip_dir(self, name: str) -> bool:
        """Return True if a subdirectory should be skipped when scanning for scripts."""
        return (name in self.skip_dirs) or name.startswith(".")

    def is_script_file(self, path: Path) -> bool:
        """Return True if a file path has a valid script filename."""
        if path.suffix.lower() != ".py":
            return False

        stem = path.stem
        return bool(stem) and (not stem.startswith("__"))

    def scan_script_files(self, folder: Path) -> list[Path]:
        """Recursively find Python script files in a folder, skipping virtualenv and cache dirs."""
        results: list[Path] = []
        visited_dirs: set[Path] = set()

        def walk(current: Path) -> None:
            if (not current.exists()) or (not current.is_dir()):
                return

            try:
                resolved = current.resolve()
            except OSError:
                return

            if resolved in visited_dirs:
                return

            visited_dirs.add(resolved)

            try:
                entries = list(current.iterdir())
            except OSError:
                return

            for entry in entries:
                if entry.is_dir():
                    if self.should_skip_dir(entry.name):
                        continue

                    walk(entry)
                elif entry.is_file():
                    if self.is_script_file(entry):
                        results.append(entry)

        walk(folder)
        return results

    def get_detected_scripts(self, force: bool = False) -> list[str]:
        """Return a sorted, cached list of detected script names across all script directories."""
        now = time.monotonic()

        if (
            (not force)
            and self.detected_scripts_time
            and ((now - self.detected_scripts_time) < self.detected_scripts_ttl)
        ):
            return self.detected_scripts

        found: list[str] = []
        seen: set[str] = set()

        for folder in self.get_script_dirs():
            for file in self.scan_script_files(folder):
                key = file.stem.lower()

                if key not in seen:
                    seen.add(key)
                    found.append(file.stem)

        found.sort(key=str.lower)
        self.detected_scripts = found
        self.detected_scripts_time = now
        return found

    def get_script_path(self, name: str, folder: Path | None = None) -> Path | None:
        if folder is None:
            folder = paths.scripts

        target_name = f"{name.lower()}.py"

        for file in self.scan_script_files(folder):
            if file.name.lower() == target_name:
                return file

        return None

    def get_proxy_code(self) -> str:
        methods_code = ""

        for name, func in inspect.getmembers(MeltdownAPI, predicate=inspect.isfunction):
            if name.startswith("_"):
                continue

            if isinstance(MeltdownAPI.__dict__.get(name), staticmethod):
                continue

            sig = inspect.signature(func)
            params = []
            kwarg_pairs = []

            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue

                if param.default is inspect._empty:
                    params.append(f"{param_name}")
                else:
                    params.append(f"{param_name}={param.default!r}")

                kwarg_pairs.append(f'"{param_name}": {param_name}')

            params_str = ", ".join(["self", *params])
            kwargs_str = "{" + ", ".join(kwarg_pairs) + "}"
            methods_code += f'    def {name}({params_str}):\n        return self._call("{name}", **{kwargs_str})\n\n'

        return f"""import sys
import os
import json
import importlib.util

class MeltdownError(Exception):
    pass

class MeltdownAPI:
    def __init__(self):
        self.f_out = sys.stdout
        self.f_in = sys.stdin
        sys.stdout = sys.stderr
        self.argument = os.environ.get("MELTDOWN_SCRIPT_ARG", "")

    def _call(self, method, **kwargs):
        req = json.dumps({{"method": method, "kwargs": kwargs}})
        self.f_out.write(req + "\\n")
        self.f_out.flush()
        res_line = self.f_in.readline()

        if not res_line:
            sys.exit(0)

        res = json.loads(res_line)

        if "error" in res:
            raise MeltdownError(res["error"])

        return res.get("result")

{methods_code}
if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)

    script_path = sys.argv[1]
    sys.argv = [script_path, *sys.argv[2:]]
    api = MeltdownAPI()
    spec = importlib.util.spec_from_file_location("script_module", script_path)

    if spec and spec.loader:
        try:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, "main"):
                module.main(api)
        except KeyboardInterrupt:
            pass
"""

    def get_proxy_path(self) -> Path | None:
        """Write the proxy module scripts import, and return where it is."""

        if self.proxy_path and self.proxy_path.exists():
            return self.proxy_path

        # The program directory is read-only on some installs (Nix store,
        # system packages), so fall back to the user's data directory.
        for folder in (Path(app.here), paths.data_dir):
            proxy_path = folder / "exportable" / "meltdown_proxy.py"

            try:
                proxy_path.parent.mkdir(parents=True, exist_ok=True)
                proxy_path.write_text(self.get_proxy_code(), encoding="utf-8")
            except OSError:
                continue

            self.proxy_path = proxy_path
            return proxy_path

        return None

    def run(self, name: str) -> None:
        parts = name.strip().split(maxsplit=1)

        if not parts:
            return

        name = parts[0]
        argument = parts[1] if len(parts) > 1 else ""
        script_path = None

        for folder in self.get_script_dirs():
            script_path = self.get_script_path(name, folder)

            if script_path:
                break

        if not script_path:
            display.print(f"Script `{name}` not found.", do_format=True)
            return

        api = MeltdownAPI(app, name, argument)
        self.stop_script(api.tab_id)
        flake_path = script_path.parent / "flake.nix"
        shell_path = script_path.parent / "shell.nix"
        clean_env = os.environ.copy()
        app.clean_key_env(clean_env)
        clean_env["MELTDOWN_SCRIPT_ARG"] = argument
        proxy_path = self.get_proxy_path()

        if not proxy_path:
            display.print("Can't create the script proxy file.")
            return

        exportable_dir = str(proxy_path.parent)

        try:
            if "IN_NIX_SHELL" in clean_env:
                del clean_env["IN_NIX_SHELL"]

            if "LD_LIBRARY_PATH" in clean_env:
                if "LD_LIBRARY_PATH_ORIG" in clean_env:
                    clean_env["LD_LIBRARY_PATH"] = clean_env["LD_LIBRARY_PATH_ORIG"]
                else:
                    del clean_env["LD_LIBRARY_PATH"]

            for key in [
                "PYTHONHOME",
                "PYTHONPATH",
                "PYTHONEXECUTABLE",
                "APPDIR",
                "APPIMAGE",
            ]:
                clean_env.pop(key, None)

            clean_env["PYTHONPATH"] = exportable_dir
            cmd: list[str] = []

            if flake_path.exists():
                cmd = [
                    "nix",
                    "develop",
                    "--command",
                    "python3",
                    str(proxy_path),
                    str(script_path),
                ]
            elif shell_path.exists():
                run_cmd = shlex.join(["python3", str(proxy_path), str(script_path)])
                cmd = ["nix-shell", "--run", run_cmd]
            else:
                req_path = script_path.parent / "requirements.txt"
                venv_path = script_path.parent / "venv"

                if req_path.exists():
                    if not venv_path.exists():
                        api.echo(f"Creating virtual environment for {name}...")
                        venv.create(venv_path, with_pip=True)
                        api.echo(f"Installing dependencies for {name}...")

                        if os.name == "nt":
                            pip_path = venv_path / "Scripts" / "pip.exe"
                        else:
                            pip_path = venv_path / "bin" / "pip"

                        try:
                            subprocess.run(
                                [str(pip_path), "install", "-r", str(req_path)],
                                env=clean_env,
                                check=True,
                                capture_output=True,
                            )
                        except subprocess.CalledProcessError as e:
                            error_msg = (
                                f"Failed to install dependencies for `{name}`:\n"
                            )

                            error_msg += e.stdout.decode(errors="replace")
                            error_msg += e.stderr.decode(errors="replace")
                            api.print(error_msg.strip())
                            shutil.rmtree(venv_path, ignore_errors=True)
                            return

                        api.echo(f"Dependencies installed for {name}.")

                    if os.name == "nt":
                        python_cmd = str(venv_path / "Scripts" / "python.exe")
                    else:
                        python_cmd = str(venv_path / "bin" / "python")

                    cmd = [python_cmd, str(proxy_path), str(script_path)]
                else:
                    cmd = ["python3", str(proxy_path), str(script_path)]

            def run_subprocess() -> None:
                proc = None

                try:
                    proc = subprocess.Popen(
                        cmd,
                        cwd=script_path.parent,
                        env=clean_env,
                        stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE,
                        text=True,
                        encoding="utf-8",
                        bufsize=1,
                        start_new_session=True,
                    )

                    self.running_scripts[api.tab_id] = proc
                    self.script_names[api.tab_id] = name

                    if proc.stdout is None or proc.stdin is None:
                        return

                    while True:
                        line = proc.stdout.readline()

                        if not line:
                            break

                        try:
                            req = json.loads(line)
                        except json.JSONDecodeError:
                            if line.strip():
                                utils.dprint("Script stdout ignored:", line.strip())

                            continue

                        # Anything else the script writes to its real stdout
                        # (a child process printing a number) is not a request.
                        # Answering it would shift every later reply by one.
                        if (not isinstance(req, dict)) or ("method" not in req):
                            continue

                        try:
                            method_name = req["method"]
                            kwargs = req.get("kwargs", {})
                            method = getattr(api, method_name)
                            res = method(**kwargs)
                            proc.stdin.write(json.dumps({"result": res}) + "\n")
                            proc.stdin.flush()
                        except BrokenPipeError:
                            break
                        except Exception as e:
                            try:
                                proc.stdin.write(json.dumps({"error": str(e)}) + "\n")
                                proc.stdin.flush()
                            except BrokenPipeError:
                                break

                    proc.wait()
                except Exception as e:
                    utils.dprint(f"Error running script {name}: {e}")
                finally:
                    current = self.running_scripts.get(api.tab_id)

                    # A script that died or was stopped in the middle of a
                    # generator response would leave that stream open forever.
                    # Skip it if a newer script already took over the tab.
                    if (current is None) or (current is proc):
                        models.end_generator(api.tab_id)

                    if proc:
                        if self.running_scripts.get(api.tab_id) == proc:
                            self.running_scripts.pop(api.tab_id, None)
                            self.script_names.pop(api.tab_id, None)

                        if proc.stdin:
                            try:
                                proc.stdin.close()
                            except Exception:
                                pass

                        if proc.stdout:
                            try:
                                proc.stdout.close()
                            except Exception:
                                pass

            proc_thread = threading.Thread(target=run_subprocess, daemon=True)
            proc_thread.start()
        except Exception as e:
            utils.dprint(f"Exception preparing script {name}: {e}")

    def show_help(
        self, tab_id: str | None = None, filter_text: str | None = None
    ) -> None:
        from .display import display

        text = self.get_scriptdoc(filter_text=filter_text)
        display.print(text, tab_id=tab_id)
        display.format_text(tab_id=tab_id, mode="all")

    def get_scriptdoc(self, inst: bool = False, filter_text: str | None = None) -> str:
        text = ""

        if not filter_text:
            text += "# Scripts\n\n"
            text += "How to use the MeltdownAPI in your scripts.\n\n"
            text += "## Usage\n\n"
            text += "Every script must define a `main(api)` function as its entry point. The `api` argument is an instance of `MeltdownAPI`.\n\n"
            text += "```python\n"
            text += "def main(api):\n"
            text += '    api.prompt("How are you?")\n'
            text += "```\n\n"
            text += "You can pass an argument string like:\n\n"
            text += "`/script sum 2 + 2`\n\n"
            text += "`/script greet Joe`\n\n"
            text += "In the script you can access `api.argument`\n\n"
            text += "---\n\n"
            text += "## Functions\n\n"
            text += "Here are the available functions you can use in your scripts:\n\n"

        methods = inspect.getmembers(MeltdownAPI, predicate=inspect.isfunction)

        for name, func in methods:
            if name.startswith("_"):
                continue

            if isinstance(MeltdownAPI.__dict__.get(name), staticmethod):
                continue

            sig = inspect.signature(func)
            header = f"{name}{sig}"
            doc = inspect.getdoc(func)

            if not doc:
                doc = "No documentation available."

            doc = doc.replace("\n", "\n\n")
            txt = "---\n\n"
            txt += f"### {name}\n\n"
            txt += f"`{header}`\n\n"
            txt += f"{doc}\n\n"

            if filter_text:
                if filter_text.lower() not in txt.lower():
                    continue

            text += txt

        if not filter_text:
            text += "---\n\n"
            text += "## Instructions to AI\n\n"
            text += "Use `api.print(text)` to show results.\n\n"

            text += (
                "Use `api.echo(text)` for temporary or progress-related messages.\n\n"
            )

            text += "No need to print the response of a prompt since it is printed automatically unless background=True is used.\n\n"

            text += (
                "The user runs a script with `/script name [argument:optional]`.\n\n"
            )

            text += "The api receives `api.argument` which is a string with everything after `/script name`.\n\n"

        text = text.strip()

        if text.endswith("---"):
            text = text[:-3].strip()

        text += "\n"
        return text

    def make_scriptdoc(self, pathstr: str) -> None:
        path = Path(pathstr)

        if (not path.parent.exists()) or (not path.parent.is_dir()):
            utils.msg(f"Invalid path: {pathstr}")
            return

        text = self.get_scriptdoc()
        files.write(path, text)
        msg = f"Saved to {path}"
        display.print(msg)
        utils.msg(msg)

    def make_script(self, text: str) -> None:
        prepend = "Use the MeltdownAPI and Commands to make a script based on the user request. Save it using the save_script tool."
        api_spec = self.get_scriptdoc()
        api_file = str(app.save_temp_file(api_spec))
        cmd_spec = commands.get_commandtext()
        cmd_file = str(app.save_temp_file(cmd_spec))

        prompt_data: dict[str, Any] = {
            "text": text,
            "prepend": prepend,
            "custom_tools": models.tools.script_tool_def,
            "files": [api_file, cmd_file],
        }

        models.stream(prompt_data)

    def open(self, name: str) -> None:
        parts = name.strip().split(maxsplit=1)

        if not parts:
            return

        name = parts[0]
        script_path = None

        for folder in self.get_script_dirs():
            script_path = self.get_script_path(name, folder)

            if script_path:
                break

        if not script_path:
            return

        app.open_generic(str(script_path))

    def is_script(self, url: str) -> bool:
        path = Path(url)

        if not self.is_script_file(path):
            return False

        for folder in self.get_script_dirs():
            try:
                rel = path.relative_to(folder)
            except ValueError:
                try:
                    rel = path.resolve().relative_to(folder.resolve())
                except (ValueError, OSError):
                    continue

            if any(self.should_skip_dir(part) for part in rel.parts[:-1]):
                continue

            return True

        return False

    def stop_script(self, tab_id: str | None = None) -> None:
        if not tab_id:
            tab_id = display.current_tab

        proc = self.running_scripts.get(tab_id)

        if proc:
            if os.name == "nt":
                try:
                    subprocess.call(
                        ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception:
                    pass
            else:
                import signal

                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except Exception:
                    pass

            try:
                proc.terminate()
            except Exception:
                pass

            try:
                proc.kill()
            except Exception:
                pass

    def stop_all(self) -> None:
        tab_ids = list(self.running_scripts.keys())

        for tab_id in tab_ids:
            self.stop_script(tab_id)

    def show_running(self) -> None:
        if not self.running_scripts:
            Dialog.show_message(app.lang("no_running_scripts"))
            return

        dialog = Dialog(app.lang("title_running_scripts"), top_frame=True)
        container = dialog.top_frame
        row = 0

        def make_stop(tid: str, frame: tk.Frame) -> Any:
            def stop() -> None:
                self.stop_script(tid)
                frame.destroy()

                if not container.winfo_children():
                    dialog.hide()

            return stop

        for tab_id in list(self.running_scripts.keys()):
            name = self.script_names.get(tab_id, "unknown")
            bg = app.theme.dialog_top_frame
            row_frame = tk.Frame(container, background=bg)
            row_frame.grid(row=row, column=0, sticky="ew", padx=4, pady=2)
            row_frame.grid_columnconfigure(0, weight=1)
            label = tk.Label(row_frame, text=f"{name} ({tab_id})", anchor="w")

            label.configure(
                background=bg,
                foreground=app.theme.dialog_foreground,
                font=app.theme.font(),
            )

            label.grid(row=0, column=0, sticky="w", padx=(4, 8))

            btn = widgetutils.get_button(
                row_frame, app.lang("btn_stop"), make_stop(tab_id, row_frame)
            )

            btn.grid(row=0, column=1, sticky="e", padx=4)
            row += 1

        container.grid_columnconfigure(0, weight=1)
        dialog.make_button(app.lang("cmd_ok"), lambda: dialog.hide())
        dialog.show()

    def menu(self) -> None:
        cmds = Commands()
        cmds.add(app.lang("menu_list"), lambda e: listfiles.list_scripts())
        cmds.add(app.lang("menu_running"), lambda e: scripts.show_running())
        Dialog.show_dialog(app.lang("title_scripts_menu"), commands=cmds)


scripts = Scripts()
