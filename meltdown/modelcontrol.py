from __future__ import annotations

# Standard
import tkinter as tk
from typing import Any

# Modules
from .app import app
from .config import config
from .entrybox import EntryBox
from .files import files


class ModelControl:
    def __init__(self) -> None:
        self.models: list[str]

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

        def on_right_click(event: Any, filebox: FileBox) -> None:
            menu = Menu()
            current_files = filebox.get_files()

            def paste() -> None:
                ptext = utils.get_paste()

                if ptext:
                    for line in filter(None, map(str.strip, ptext.split("\n"))):
                        filebox.add_file(line)

            menu.add(text="Paste", command=lambda e: paste())

            if current_files:
                menu.add(text="Clear", command=lambda e: filebox.clear())

            inputs = files.get_list("models")
            items = [f for f in inputs if f not in current_files]
            items = items[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    if item not in filebox.get_files():
                        filebox.add_file(item)

                utils.fill_recent(menu, items, "\n".join(current_files), cmd)

            menu.show(event)

        cmds = Commands()
        cmds.add("Browse", lambda e: self.browse(), no_hide=True)
        cmds.add("Tab", self.pick_tab, no_hide=True)
        model_list = self.get()

        Dialog.show_modelbox(
            "models",
            "Active Models",
            models=model_list,
            commands=cmds,
            start_maximized=maxed,
        )

        filebox = Dialog.current_filebox

        if isinstance(filebox, FileBox):

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, filebox))

            bind_rc(filebox)
            bind_rc(filebox.canvas)
            bind_rc(filebox.inner_frame)

            orig_add_file = filebox.add_file

            def new_add_file(file_path: str) -> None:
                orig_add_file(file_path)

                if filebox.items:
                    last_item = filebox.items[-1]
                    bind_rc(last_item)

                    for child in last_item.winfo_children():
                        bind_rc(child)

            filebox.add_file = new_add_file  # type: ignore[method-assign]

            for item in filebox.items:
                bind_rc(item)

                for child in item.winfo_children():
                    bind_rc(child)



modelcontrol = ModelControl()
