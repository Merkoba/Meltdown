from __future__ import annotations

# Standard
import tkinter as tk
from typing import Any

# Modules
from .app import app
from .config import config
from .entrybox import EntryBox
from .files import files
from .utils import utils
from .args import args
from .menus import Menu
from .dialogs import Dialog, Commands
from .modelbox import ModelBox


class ModelControl:
    def __init__(self) -> None:
        self.models: list[str] = []

    def get(self) -> list[str]:
        return self.models

    def set_models(self, models: list[str]) -> None:
        self.models = models
        app.update_input()

    def show_context(
        self,
        event: Any = None,
        only_items: bool = False,
        target: tk.Widget | None = None,
    ) -> None:
        from .widgets import widgets

        widgets.show_menu_items(
            "model",
            "models",
            lambda m: self.set(m),
            event,
            only_items=only_items,
            alt_cmd=lambda m: self.forget(m, event),
            target=target,
        )

    def set(self, m: str) -> None:
        config.set("model", m)

    def forget(self, m: str, event: Any) -> None:
        files.remove_model(m)
        self.show_context(event)

    def show_recent(self, event: Any = None, target: tk.Widget | None = None) -> None:
        self.show_context(event, only_items=True, target=target)

    def change(self, name: str) -> None:
        if not name:
            return

        name = name.lower()
        list = files.get_list("models")

        if not list:
            return

        for item in list:
            if name in item.lower():
                self.set(item)
                return

    def is_focused(self) -> bool:
        focused = app.focused()

        if not focused:
            return False

        if isinstance(focused, EntryBox):
            return focused == self.model

        return False

    def edit_models(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:
        from .display import display

        def on_right_click(event: Any, modelbox: ModelBox) -> None:
            menu = Menu()
            current_models = modelbox.get_models()
            target_item = modelbox.get_item_frame(event.widget)

            if target_item not in modelbox.items:
                target_item = None

            def paste() -> None:
                ptext = utils.get_paste()

                if ptext:
                    for line in filter(None, map(str.strip, ptext.split("\n"))):
                        modelbox.add_model(line)

            menu.add(text="Paste", command=lambda e: paste())

            if current_models:
                menu.add(text="Clear", command=lambda e: modelbox.clear())

            inputs = files.get_list("models")
            items = [f for f in inputs if f not in current_models]
            items = items[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    if target_item:
                        modelbox.add_model(item, replace_item=target_item)
                    elif item not in modelbox.get_models():
                        modelbox.add_model(item)

                utils.fill_recent(menu, items, "\n".join(current_models), cmd)

            menu.show(event)

        def add_model_cmd(ans: Any = None) -> None:
            def on_ok(entry: Any) -> None:
                if entry and entry.get():
                    mb = Dialog.current_modelbox
                    if mb:
                        mb.add_model(entry.get())

            Dialog.show_input("Add Model", on_ok)

        cmds = Commands()
        cmds.add("Add", add_model_cmd, no_hide=True)
        model_list = self.get()

        Dialog.show_modelbox(
            "models",
            "Active Models",
            models=model_list,
            commands=cmds,
            start_maximized=maxed,
        )

        modelbox = Dialog.current_modelbox

        if isinstance(modelbox, ModelBox):

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, modelbox))

            bind_rc(modelbox)
            bind_rc(modelbox.canvas)
            bind_rc(modelbox.inner_frame)
            orig_add_model = modelbox.add_model

            def new_add_model(model_name: str, replace_item: tk.Frame | None = None) -> None:
                orig_add_model(model_name, replace_item=replace_item)

                for item in modelbox.items:
                    bind_rc(item)

                    for child in item.winfo_children():
                        bind_rc(child)

            modelbox.add_model = new_add_model  # type: ignore[method-assign]

            for item in modelbox.items:
                bind_rc(item)

                for child in item.winfo_children():
                    bind_rc(child)


modelcontrol = ModelControl()
