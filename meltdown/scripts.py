from __future__ import annotations

# Standard
import queue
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


class MeltdownAPI:
    def __init__(self, app_instance: Any) -> None:
        pass

    def get_input(self, title: str) -> str:
        result_queue: queue.Queue[str] = queue.Queue()

        def action(res: str) -> None:
            result_queue.put(res)

        def show_dialog() -> None:
            Dialog.show_input(title, action)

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


class Scripts:
    def run(self, name: str) -> None:
        target_name = f"{name.lower()}.py"
        script_path = None

        for file in paths.scripts.iterdir():
            if file.is_file() and (file.name.lower() == target_name):
                script_path = file
                break

        if not script_path:
            display.print(f"Script {name} not found.")
            return

        api = MeltdownAPI(app)
        spec = importlib.util.spec_from_file_location(name, script_path)

        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, "main"):
                import threading

                thread = threading.Thread(target=module.main, args=(api,), daemon=True)
                thread.start()
            else:
                utils.dprint(f"Error: Script {name} is missing the main(api) function.")


scripts = Scripts()
