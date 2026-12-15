from __future__ import annotations

# Standard
import json
import time
import socket
import urllib.request
import tkinter as tk
from typing import Any
from collections.abc import Callable

# Modules
from .app import app
from .args import args
from .config import config
from .files import files
from .dialogs import Dialog, Commands
from .modelbox import ModelBox
from .display import display
from .menus import Menu


class ModelControl:
    def __init__(self) -> None:
        self.dialog: Dialog | None = None
        self.llama_server = ""
        self.llama_server_time = 0.0

    def get(self) -> list[str]:
        return config.models

    def show_context(
        self,
        event: Any = None,
        target: tk.Widget | None = None,
        mode: str = "normal",
        cmd: Callable[..., Any] | None = None,
        alt_cmd: Callable[..., Any] | None = None,
    ) -> None:
        from .widgets import widgets

        if not cmd:
            cmd = lambda m: self.add_model(m)

        if not alt_cmd:
            alt_cmd = lambda m: self.forget(m, event)

        widgets.show_menu_items(
            "models",
            "models",
            cmd,
            event,
            alt_cmd,
            target=target,
            mode=mode,
            ignore=self.get(),
        )

    def set(self, models: list[str]) -> None:
        config.set("models", models)

    def forget(self, m: str, event: Any) -> None:
        files.remove_model(m)

    def show_recent(self, event: Any = None, target: tk.Widget | None = None) -> None:
        self.show_context(event, mode="items", target=target)

    def change(self, name: str) -> None:
        if not name:
            return

        name = name.lower()

        def check(models: list[str]) -> bool:
            if not models:
                return False

            for item in models:
                if config.models and (config.models[0] == item):
                    continue

                if name in item.lower():
                    self.add_model(item, by="user")
                    return True

            return False

        if check(config.models):
            return

        if check(files.get_list("models")):
            return

    def edit_models_add(self, name: str = "") -> None:
        self.edit_models(auto_run_command=1, add_name=name)

    def edit_models(
        self,
        maxed: bool = False,
        text: str | None = None,
        add_line: bool = False,
        auto_run_command: int = 0,
        add_name: str = "",
    ) -> None:

        def on_right_click(event: Any, modelbox: ModelBox) -> None:
            target_item: tk.Widget | None = modelbox.get_item_frame(event.widget)

            if target_item not in modelbox.items:
                target_item = None

            def cmd(item: str) -> None:
                if target_item:
                    modelbox.add_model(item, replace_item=target_item)  # type: ignore
                elif item not in modelbox.get_models():
                    modelbox.add_model(item)

            self.show_context(event, mode="full", cmd=cmd)

        def add_model_cmd(ans: Any = None) -> None:
            def on_ok(name: Any) -> None:
                self.add_model(name)

            Dialog.show_input(app.lang("title_add_model"), on_ok, value=add_name)

        def recent_model_cmd(ans: Any = None) -> None:
            self.show_context(ans["event"], mode="items", target=ans["modelbox"])

        def keys_model_cmd(ans: Any = None) -> None:
            self.show_providers(ans["event"])

        cmds = Commands()
        cmds.add(app.lang("cmd_add"), add_model_cmd, no_hide=True)
        cmds.add(app.lang("cmd_recent"), recent_model_cmd, no_hide=True)
        cmds.add("API", keys_model_cmd, no_hide=True)
        model_list = self.get()

        d = Dialog.show_modelbox(
            "models",
            app.lang("title_models"),
            models=model_list,
            commands=cmds,
            start_maximized=maxed,
            auto_run_command=auto_run_command,
        )

        if d:
            self.dialog = d

        modelbox = self.get_modelbox()

        if isinstance(modelbox, ModelBox):

            def on_left_click(event: Any, model_name: str) -> None:
                target_item = modelbox.get_item_frame(event.widget)

                if target_item not in modelbox.items:
                    target_item = None  # type: ignore

                def on_ok(name: Any) -> None:
                    if target_item:
                        modelbox.add_model(name, replace_item=target_item)  # type: ignore
                    elif name not in modelbox.get_models():
                        modelbox.add_model(name)

                cmds = Commands()
                cmds.add(app.lang("to_use"), lambda a: self.add_model(model_name))

                Dialog.show_input(
                    app.lang("title_edit_model"), on_ok, value=model_name, commands=cmds
                )

            modelbox.on_model_click_callback = on_left_click

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, modelbox))

            bind_rc(modelbox)
            bind_rc(modelbox.canvas)
            bind_rc(modelbox.inner_frame)
            orig_add_model = modelbox.add_model

            def new_add_model(
                model_name: str,
                replace_item: tk.Frame | None = None,
                append: bool = False,
                save: bool = True,
            ) -> None:
                orig_add_model(
                    model_name, replace_item=replace_item, append=append, save=save
                )

                for item in modelbox.items:
                    bind_rc(item)

                    for child in item.winfo_children():
                        bind_rc(child)

            modelbox.add_model = new_add_model  # type: ignore

            for item in modelbox.items:
                bind_rc(item)

                for child in item.winfo_children():
                    bind_rc(child)

    def add_model(self, model: str, by: str = "normal") -> None:
        if self.is_special(model):
            return

        box = self.get_modelbox()

        if box:
            box.add_model(model)  # type: ignore
        else:
            models = config.models.copy()

            if model in models:
                models.remove(model)

            models.insert(0, model)
            config.set("models", models, by=by)

    def get_modelbox(self) -> tk.Widget | None:
        dialog = Dialog.get_by_id("models")

        if dialog and dialog.modelbox:
            return dialog.modelbox

        return None

    def clear(self) -> None:
        box = self.get_modelbox()

        if box:
            box.clear()  # type: ignore
        else:
            self.set([])

    def show_providers(self, event: Any = None) -> None:
        from .widgets import widgets

        widgets.show_models_menu(event)

    def last_model(self) -> None:
        model = display.last_model()

        if model and (not modelcontrol.is_special(model)):
            self.add_model(model)

    def update_theme(self) -> None:
        box = self.get_modelbox()

        if box and hasattr(box, "update_theme"):
            box.update_theme()  # pyright: ignore[reportAttributeAccessIssue]

    def show_llama_models(self, event: Any = None) -> None:
        from .menumanager import MenuManager

        models = self.get_llama_models()

        if models:
            menu = Menu()

            for m in models:
                model = f"{self.get_llama_server()}::{m}"
                menu.add(m, lambda e, m=model: self.add_model(m))

            if event:
                menu.show(event)
            else:
                widget = MenuManager.get_model_button()
                menu.show(widget=widget)

    def get_llama_server(self) -> str:
        if args.llama_server:
            return args.llama_server

        now = time.monotonic()

        # This is asked for on every title update, and probing the ports
        # each time can stall the interface, so remember the answer a while.
        if self.llama_server and ((now - self.llama_server_time) < 10.0):
            return self.llama_server

        lh = "http://localhost"
        server = f"{lh}:8080"

        for port in [8080, 11434]:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)

                if s.connect_ex(("localhost", port)) == 0:
                    server = f"{lh}:{port}"
                    break

        self.llama_server = server
        self.llama_server_time = now
        return server

    def replace_llama_text(self, text: str) -> str:
        if not text:
            return text

        url = self.get_llama_server()

        if url and url in text:
            return text.replace(url, "llama")

        return text

    def get_llama_models(self) -> list[str]:
        url = f"{self.get_llama_server()}/v1/models"

        try:
            req = urllib.request.Request(url)

            with urllib.request.urlopen(req, timeout=2) as response:
                data = json.loads(response.read().decode("utf-8"))
                items = []

                if isinstance(data, dict):
                    if "data" in data:
                        if isinstance(data["data"], list):
                            items = data["data"]
                        elif isinstance(data["data"], dict):
                            items = list(data["data"].values())
                elif isinstance(data, list):
                    items = data

                return [
                    item["id"]
                    for item in items
                    if isinstance(item, dict) and "id" in item
                ]
        except Exception:
            pass

        return []

    def is_special(self, model_name: str) -> bool:
        return model_name.startswith(("Script (", "Generator"))


modelcontrol = ModelControl()
