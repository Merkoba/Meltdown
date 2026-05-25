from __future__ import annotations

# Standard
import tkinter as tk
from typing import Any

# Modules
from .config import config
from .files import files
from .utils import utils
from .args import args
from .menus import Menu
from .dialogs import Dialog, Commands
from .modelbox import ModelBox


class ModelControl:
    def __init__(self) -> None:
        self.dialog: Dialog | None = None

    def get(self) -> list[str]:
        return config.models

    def show_context(
        self,
        event: Any = None,
        target: tk.Widget | None = None,
        mode: str = "normal",
    ) -> None:
        from .widgets import widgets

        widgets.show_menu_items(
            "models",
            "models",
            lambda m: self.add_model(m),
            event,
            alt_cmd=lambda m: self.forget(m, event),
            target=target,
            mode=mode,
            ignore=self.get(),
        )

    def set(self, m: str) -> None:
        config.set("models", m)

    def forget(self, m: str, event: Any) -> None:
        files.remove_model(m)
        self.show_context(event)

    def show_recent(self, event: Any = None, target: tk.Widget | None = None) -> None:
        self.show_context(event, mode="items", target=target)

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

    def edit_models(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:

        def on_right_click(event: Any, modelbox: ModelBox) -> None:
            menu = Menu()
            current_models = modelbox.get_models()
            target_item: tk.Widget | None = modelbox.get_item_frame(event.widget)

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
                        modelbox.add_model(item, replace_item=target_item)  # type: ignore
                    elif item not in modelbox.get_models():
                        modelbox.add_model(item)

                utils.fill_recent(menu, items, "\n".join(current_models), cmd)

            menu.show(event)

        def add_model_cmd(ans: Any = None) -> None:
            def on_ok(name: Any) -> None:
                self.add_model(name)

            Dialog.show_input("Add Model", on_ok)

        def recent_model_cmd(ans: Any = None) -> None:
            self.show_context(ans["event"], mode="items", target=ans["modelbox"])

        cmds = Commands()
        cmds.add("Add", add_model_cmd, no_hide=True)
        cmds.add("Recent", recent_model_cmd, no_hide=True)
        model_list = self.get()

        d = Dialog.show_modelbox(
            "models",
            "Active Models",
            models=model_list,
            commands=cmds,
            start_maximized=maxed,
        )

        if d:
            self.dialog = d

        modelbox = self.get_modelbox()

        if isinstance(modelbox, ModelBox):

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, modelbox))

            bind_rc(modelbox)
            bind_rc(modelbox.canvas)
            bind_rc(modelbox.inner_frame)
            orig_add_model = modelbox.add_model

            def new_add_model(
                model_name: str, replace_item: tk.Frame | None = None
            ) -> None:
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

    def add_model(self, model: str) -> None:
        box = self.get_modelbox()

        if box:
            box.add_model(model)  # type: ignore

    def get_modelbox(self) -> tk.Widget | None:
        if not self.dialog:
            return None

        return self.dialog.modelbox


modelcontrol = ModelControl()
