from __future__ import annotations

# Standard
import queue
import threading
import importlib.util
from typing import Any

# Modules
from .app import app
from .utils import utils
from .config import config
from .paths import paths
from .display import display
from .models import models
from .dialogs import Dialog
from .formats import formats
from .inputcontrol import inputcontrol
from .commands import commands


class MeltdownAPI:
    @staticmethod
    def get_convo() -> Any:
        tabconvo = display.get_tab_convo()

        if (not tabconvo) or (not tabconvo.convo.items):
            return None

        return tabconvo.convo

    def __init__(self, app_instance: Any) -> None:
        pass

    def get_input(self, title: str = "Enter Text") -> str:
        result_queue: queue.Queue[str] = queue.Queue()

        def action(res: str) -> None:
            result_queue.put(res)

        def show_dialog() -> None:
            Dialog.show_input(title, action)

        app.root.after(0, show_dialog)
        return str(result_queue.get())

    def textbox(self, title: str = "Enter Text") -> str:
        result_queue: queue.Queue[str] = queue.Queue()

        def action(ans: dict[str, Any]) -> None:
            result_queue.put(ans["text"])

        def show_dialog() -> None:
            Dialog.show_textbox("script_textbox", title, action)

        app.root.after(0, show_dialog)
        return str(result_queue.get())

    def print(self, text: str) -> None:
        app.root.after(0, lambda: display.print(text))

    def echo(self, text: str) -> None:
        app.root.after(0, lambda: display.print(text, do_format=True))

    def make_tab(self, name: str | None = None) -> None:
        app.root.after(0, lambda: display.new_tab(name))

    def prompt(
        self, text: str = "", files: list[str] | None = None, model: str = ""
    ) -> None:
        if not model:
            if not config.models:
                return

            model = config.models[0]

        prompt_data = {
            "text": text,
            "files": files,
            "model": model,
        }

        app.root.after(0, lambda: models.stream(prompt_data))

    def browse(self) -> Any:
        return app.pick_files()

    def get_raw(self) -> str:
        convo = self.get_convo()
        return formats.get_raw(convo)

    def get_text(self) -> str:
        convo = self.get_convo()
        return formats.get_text(convo)

    def get_markdown(self) -> str:
        convo = self.get_convo()
        return formats.get_markdown(convo)

    def get_json(self) -> str:
        convo = self.get_convo()
        return formats.get_json(convo)

    def write(self, text: str | None = None) -> None:
        app.root.after(0, lambda: inputcontrol.write(text=text))

    def command(self, cmd: str = "") -> None:
        if not cmd:
            return

        split = cmd.split(" ")
        key = split[0]
        argument = " ".join(filter(None, split[1:]))
        app.root.after(0, lambda: commands.run(key, argument))


class Scripts:
    def run(self, name: str) -> None:
        target_name = f"{name.lower()}.py"
        script_path = None

        for file in paths.scripts.iterdir():
            if file.is_file() and (file.name.lower() == target_name):
                script_path = file
                break

        if not script_path:
            display.print(f"Script `{name}` not found.", do_format=True)
            return

        api = MeltdownAPI(app)
        spec = importlib.util.spec_from_file_location(name, script_path)

        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, "main"):
                thread = threading.Thread(target=module.main, args=(api,), daemon=True)
                thread.start()
            else:
                utils.dprint(f"Error: Script {name} is missing the main(api) function.")


scripts = Scripts()
