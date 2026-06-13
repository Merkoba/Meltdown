from __future__ import annotations

# Standard
import sys
import queue
import importlib.util
from pathlib import Path
from typing import Any

# Modules
from .app import app
from .paths import paths
from .display import display
from .models import models
from .dialogs import Dialog


class MeltdownAPI:
    def __init__(self, app_instance):
        self._app = app_instance
        self.session_id = self._app.get_active_session_id()

    def get_input(self, title: str) -> str:
        result_queue = queue.Queue()

        def action(res):
            result_queue.put(res)

        def show_dialog():
            Dialog.show_input(title, action)

        self._app.root.after(0, show_dialog)
        return result_queue.get()

    def print(self, text: str):
        display.print(text)

    def echo(self, text: str):
        display.print(text, do_format=True)

    def prompt_model(self, prompt: str, files: list[str]) -> str:
        pass


class Scripts:
    def run(self, name: str):
        target_name = f"{name.lower()}.py"
        script_path = None

        for file in paths.scripts.iterdir():
            if file.is_file() and (file.name.lower() == target_name):
                script_path = file
                break

        if not script_path:
            dialog.print(f"Script {name} not found.")
            return

        api = MeltdownAPI(app)
        spec = importlib.util.spec_from_file_location(name, script_path)

        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, "main"):
                module.main(api)
            else:
                print(f"Error: Script {name} is missing the main(api) function.")


scripts = Scripts()
