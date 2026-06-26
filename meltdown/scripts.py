from __future__ import annotations

# Standard
import os
import sys
import venv
import queue
import shutil
import inspect
import threading
import subprocess
import importlib
import importlib.util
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


class MeltdownAPI:
    waiting_events: ClassVar[dict[str, threading.Event]] = {}

    def __init__(self, app_instance: Any, name: str) -> None:
        self.tab_id = display.current_tab
        self.name = name

    def logs_dir(self) -> str:
        """Get the absolute path to the logs directory, suitable for storing text logs."""
        return str(paths.logs)

    def images_dir(self) -> str:
        """Get the absolute path to the images directory, suitable for saving generated images."""
        return str(paths.images)

    def documents_dir(self) -> str:
        """Get the absolute path to the documents directory, suitable for saving generated documents."""
        return str(paths.documents)

    def scripts_dir(self) -> str:
        """Get the absolute path to the scripts directory, suitable for saving generated scripts."""
        return str(paths.scripts)

    def conversation(self) -> Any:
        """Get the current conversation object"""
        tabconvo = display.get_tab_convo(self.tab_id)

        if (not tabconvo) or (not tabconvo.convo.items):
            return None

        return tabconvo.convo

    def get_input(self, title: str = "Enter Text") -> str:
        """Show a dialog to get input from the user"""
        result_queue: queue.Queue[str] = queue.Queue()

        def action(res: str) -> None:
            result_queue.put(res)

        def show_dialog() -> None:
            Dialog.show_input(title, action)

        app.root.after(0, show_dialog)
        return str(result_queue.get())

    def textbox(self, title: str = "Enter Text") -> str:
        """Show a textbox to get input from the user"""
        result_queue: queue.Queue[str] = queue.Queue()

        def action(ans: dict[str, Any]) -> None:
            result_queue.put(ans["text"])

        def show_dialog() -> None:
            Dialog.show_textbox("script_textbox", title, action)

        app.root.after(0, show_dialog)
        return str(result_queue.get())

    def prompt(
        self,
        text: str = "",
        files: list[str] | None = None,
        model: str = "",
        system: str = "",
        parameters: str = "",
        custom_tools: list[dict[str, Any]] | None = None,
        custom_toolfuncs: dict[str, Any] | None = None,
        background: bool = False,
    ) -> str:
        """Prompt a model and block until the stream finishes, returning the text
        You can include files like [path1, path2, path3]
        You can define a specific model to use
        You can define a specific system prompt to use
        You can include custom tool definitions and their functions
        You can use background=True to get inference in a quiet way that is not shown or logged
        """
        if not model:
            if not config.models:
                return ""

            model = config.models[0]

        if not files:
            files = []

        prompt_data: dict[str, Any] = {
            "text": text,
            "files": files,
            "model": model,
            "system": system,
            "parameters": parameters,
            "background": background,
        }

        if custom_tools is not None:
            prompt_data["custom_tools"] = custom_tools

        if custom_toolfuncs is not None:
            prompt_data["custom_toolfuncs"] = custom_toolfuncs

        tab_id = self.tab_id
        event = threading.Event()
        MeltdownAPI.waiting_events[tab_id] = event
        app.root.after(0, lambda: models.stream(prompt_data, tab_id=tab_id))
        event.wait()
        MeltdownAPI.waiting_events.pop(tab_id, None)

        if background:
            return models.tab_responses.pop(tab_id, "")

        tabconvo = display.get_tab_convo(tab_id)

        if tabconvo and tabconvo.convo.items:
            return tabconvo.convo.items[-1].ai

        return ""

    def pick_file(self) -> str:
        """Pick a file to get its path"""
        return app.pick_file()

    def pick_files(self) -> list[str]:
        """Pick files to get their path"""
        return app.pick_files()

    def get_raw(self) -> str:
        """Get the conversation in raw format"""
        convo = self.conversation()
        return formats.get_raw(convo)

    def get_text(self) -> str:
        """Get the conversation in text format"""
        convo = self.conversation()
        return formats.get_text(convo)

    def get_markdown(self) -> str:
        """Get the conversation in markdown format"""
        convo = self.conversation()
        return formats.get_markdown(convo)

    def get_json(self) -> str:
        """Get the conversation in json format"""
        convo = self.conversation()
        return formats.get_json(convo)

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
                self.tab_id = display.current_tab

            app.root.after(0, execute_async)
            event.wait()
            MeltdownAPI.waiting_events.pop(tab_id, None)
            return

        event = threading.Event()

        def execute_command() -> None:
            commands.run(cmd, argument)
            self.tab_id = display.current_tab
            app.root.after(50, event.set)

        app.root.after(0, execute_command)
        event.wait()

    def command_async(self, cmd: str = "", argument: str | None = None) -> None:
        """Run any of the available commands asynchronously"""
        if not cmd:
            return

        def execute_command() -> None:
            commands.run(cmd, argument)
            self.tab_id = display.current_tab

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

        app.root.after(0, lambda: display.print(text, do_format=True))

    def get_config(self, key: str) -> Any:
        """Get the value of a config"""
        return getattr(config, key)

    def get_arg(self, key: str) -> Any:
        """Get the value of an argument"""
        return getattr(args, key)

    def choose(
        self, title: str, options: list[tuple[str, Any]], docked: bool = True
    ) -> Any:
        """Show a dialog with action buttons and execute the chosen option
        `options` should be a list of tuples in the form (text, function)
        If docked is True then the options appear at the bottom instead of as a modal
        """
        result_queue: queue.Queue[Any] = queue.Queue()
        cmds = Commands()

        def make_action(action_func: Any) -> Any:
            def wrapper(ans: Any) -> None:
                def run_action() -> None:
                    res = None

                    if action_func:
                        try:
                            has_parameters = bool(
                                inspect.signature(action_func).parameters
                            )
                        except (TypeError, ValueError):
                            has_parameters = False

                        if has_parameters:
                            res = action_func(ans)
                        else:
                            res = action_func()

                    result_queue.put(res)

                threading.Thread(target=run_action, daemon=True).start()

            return wrapper

        for opt in options:
            cmds.add(opt[0], make_action(opt[1]))

        def on_hide() -> None:
            result_queue.put(None)

        def show_dialog() -> None:
            Dialog.show_dialog(title, cmds, on_hide=on_hide, docked=docked)

        app.root.after(0, show_dialog)
        return result_queue.get()

    def upload(self, title: str, text: str) -> dict[str, str]:
        """Upload text to Melt and get the URL and password"""
        result_queue: queue.Queue[dict[str, str]] = queue.Queue()

        def after(url: str, password: str, tab_id: str) -> None:
            result_queue.put({"url": url, "password": password})

        def fail() -> None:
            result_queue.put({"url": "", "password": ""})

        upload.upload_text(title, text, after, fail)
        return result_queue.get()

    def get_selected(self) -> str:
        """Get the selected text in the current tab"""
        return display.get_selected_text(self.tab_id)

    def set_clipboard(self, text: str) -> None:
        """Set the text to the clipboard"""
        utils.copy(text)

    def get_clipboard(self) -> str:
        """Get the text from the clipboard"""
        return utils.get_paste()


class Scripts:
    def get_script_path(self, name: str, folder: Path | None = None) -> Path | None:
        if folder is None:
            folder = paths.scripts

        target_name = f"{name.lower()}.py"

        if folder.exists() and folder.is_dir():
            for file in folder.rglob(target_name):
                if file.is_file():
                    return file

        return None

    def run(self, name: str) -> None:
        script_path = self.get_script_path(name)

        if not script_path:
            folder = Path(".scripts")
            script_path = self.get_script_path(name, folder)

        if not script_path:
            folder = Path(app.here, "scripts")
            script_path = self.get_script_path(name, folder)

        if not script_path:
            display.print(f"Script `{name}` not found.", do_format=True)
            return

        api = MeltdownAPI(app, name)
        flake_path = script_path.parent / "flake.nix"
        shell_path = script_path.parent / "shell.nix"
        orig_sys_path = sys.path.copy()
        clean_env = os.environ.copy()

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

            env_vars = {}

            if flake_path.exists() or shell_path.exists():
                py_cmd = 'import sys; import os; print("PYTHONPATH_OUTPUT=" + ":".join(sys.path)); print("__ENV_START__"); [print(f"{k}={v}") for k,v in os.environ.items()]'

                if flake_path.exists():
                    cmd = ["nix", "develop", "--command", "python3", "-c", py_cmd]
                else:
                    cmd = ["nix-shell", "--run", f"python3 -c '{py_cmd}'"]

                try:
                    result = subprocess.run(
                        cmd,
                        cwd=script_path.parent,
                        env=clean_env,
                        check=True,
                        capture_output=True,
                    )

                    python_path = ""
                    parsing_env = False

                    forbidden_keys = [
                        "TMP",
                        "TMPDIR",
                        "TEMP",
                        "TEMPDIR",
                        "NIX_BUILD_TOP",
                        "IN_NIX_SHELL",
                        "PWD",
                        "OLDPWD",
                    ]

                    for line in result.stdout.decode().splitlines():
                        if line == "__ENV_START__":
                            parsing_env = True
                            continue

                        if not parsing_env:
                            if line.startswith("PYTHONPATH_OUTPUT="):
                                python_path = line.split("=", 1)[1]
                        elif "=" in line:
                            k, v = line.split("=", 1)

                            if k not in forbidden_keys:
                                env_vars[k] = v

                    if python_path:
                        for p in reversed(python_path.split(":")):
                            if p and p not in sys.path:
                                sys.path.insert(0, p)

                        importlib.invalidate_caches()

                except subprocess.CalledProcessError as e:
                    error_msg = f"Failed to load nix environment for `{name}`:\n"
                    error_msg += e.stdout.decode(errors="replace")
                    error_msg += e.stderr.decode(errors="replace")
                    api.print(error_msg.strip())
                    return

            req_path = script_path.parent / "requirements.txt"

            if req_path.exists():
                venv_path = script_path.parent / "venv"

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
                        error_msg = f"Failed to install dependencies for `{name}`:\n"
                        error_msg += e.stdout.decode(errors="replace")
                        error_msg += e.stderr.decode(errors="replace")
                        api.print(error_msg.strip())
                        shutil.rmtree(venv_path, ignore_errors=True)
                        return

                    api.echo(f"Dependencies installed for {name}.")

                if os.name == "nt":
                    site_packages = venv_path / "Lib" / "site-packages"
                else:
                    lib_path = venv_path / "lib"
                    python_dirs = list(lib_path.glob("python3.*"))

                    if python_dirs:
                        site_packages = python_dirs[0] / "site-packages"
                    else:
                        site_packages = None

                if site_packages and str(site_packages) not in sys.path:
                    sys.path.insert(0, str(site_packages))

            spec = importlib.util.spec_from_file_location(name, script_path)

            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                if hasattr(module, "main"):

                    def thread_target() -> None:
                        orig_env = os.environ.copy()

                        if env_vars:
                            os.environ.update(env_vars)

                        try:
                            module.main(api)
                        finally:
                            if env_vars:
                                os.environ.clear()
                                os.environ.update(orig_env)

                    thread = threading.Thread(target=thread_target, daemon=True)
                    thread.start()
                else:
                    utils.dprint(
                        f"Error: Script {name} is missing the main(api) function."
                    )
        finally:
            sys.path.clear()
            sys.path.extend(orig_sys_path)

    def get_scriptdoc(self) -> str:
        text = "# Scripts\n\n"
        text += "## Usage\n\n"
        text += "Every script must define a `main(api)` function as its entry point. The `api` argument is an instance of `MeltdownAPI`.\n\n"
        text += "When saving documents, images, or other files, the absolute path must be printed for the user.\n\n"
        text += "```python\n"
        text += "def main(api):\n"
        text += "    ...\n"
        text += "```\n\n"
        text += "Use `api.print(text)` to show results.\n\n"
        text += "Use `api.echo(text)` for temporary or progress-related messages.\n\n"
        text += "Don't add linebreaks to prints.\n\n"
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
            text += "---\n\n"
            text += f"### {name}\n\n"
            text += f"`{header}`\n\n"
            text += f"{doc}\n\n"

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
        internal = "Use the MeltdownAPI and Commands to make a script based on the user request. Save it using the save_script tool."
        api_spec = self.get_scriptdoc()
        api_file = str(app.save_temp_file(api_spec))
        cmd_spec = commands.get_commandtext()
        cmd_file = str(app.save_temp_file(cmd_spec))

        prompt_data: dict[str, Any] = {
            "text": text,
            "internal": internal,
            "custom_tools": models.tools.script_tool_def,
            "files": [api_file, cmd_file],
        }

        models.stream(prompt_data)

    def open(self, name: str) -> None:
        script_path = self.get_script_path(name)

        if not script_path:
            folder = Path(".scripts")
            script_path = self.get_script_path(name, folder)

        if not script_path:
            folder = Path(app.here, "scripts")
            script_path = self.get_script_path(name, folder)

        if not script_path:
            return

        app.open_generic(str(script_path))


scripts = Scripts()
