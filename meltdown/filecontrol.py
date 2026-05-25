from __future__ import annotations

# Standard
from typing import Any
import tkinter as tk
from pathlib import Path

# Modules
from .app import app
from .args import args
from .utils import utils
from .files import files
from .dialogs import Dialog, Commands
from .listbox import ListBox
from .menus import Menu


class FileControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.files: list[str] = []

    def pick_file(self, mode: str = "normal") -> None:
        from .widgets import widgets

        initial_dir = widgets.get_dir(None, "files")
        files = app.pick_files("Load File(s)", initial_dir)

        if not files:
            return

        self.edit_files()

        for file in files:
            if mode == "add":
                self.add_file(file)
            else:
                self.set_listbox(file)

    def add_file(self, file: str | Path) -> None:
        file = str(file)
        lb = self.get_listbox()

        if lb:
            lb.add_file(file)

    def edit_files(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:
        from .display import display

        def on_right_click(event: Any, listbox: ListBox) -> None:
            menu = Menu()
            current_files = listbox.get_files()

            def paste() -> None:
                ptext = utils.get_paste()

                if ptext:
                    for line in filter(None, map(str.strip, ptext.split("\n"))):
                        listbox.add_file(line)

            menu.add(text="Paste", command=lambda e: paste())

            if current_files:
                menu.add(text="Clear", command=lambda e: listbox.clear())

            inputs = files.get_list("files")
            all_items = [f for f in inputs if f not in current_files]
            items = []

            for item in all_items:
                if utils.is_tab_page(item):
                    tab_id = utils.get_tab_id(item)
                    tab = display.get_tab(tab_id)

                    if not tab:
                        continue

                items.append(item)

            items = items[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    if item not in listbox.get_files():
                        listbox.add_file(item)

                utils.fill_recent(menu, items, "\n".join(current_files), cmd)

            menu.show(event)

        cmds = Commands()
        cmds.add("Browse", lambda e: self.browse(), no_hide=True)
        cmds.add("Tab", self.pick_tab, no_hide=True)
        file_list = self.get()

        Dialog.show_listbox(
            "files",
            "Files or Tabs for Context",
            files=file_list,
            commands=cmds,
            start_maximized=maxed,
        )

        listbox = Dialog.current_listbox

        if isinstance(listbox, ListBox):

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, listbox))

            bind_rc(listbox)
            bind_rc(listbox.canvas)
            bind_rc(listbox.inner_frame)

            orig_add_file = listbox.add_file

            def new_add_file(file_path: str) -> None:
                orig_add_file(file_path)

                if listbox.items:
                    last_item = listbox.items[-1]
                    bind_rc(last_item)

                    for child in last_item.winfo_children():
                        bind_rc(child)

            listbox.add_file = new_add_file  # type: ignore[method-assign]

            for item in listbox.items:
                bind_rc(item)

                for child in item.winfo_children():
                    bind_rc(child)

    def format_files(self, text: str) -> str:
        files = list(filter(None, map(str.strip, text.split("\n"))))
        return "\n".join(dict.fromkeys(files))

    def set(self, files: list[str]) -> None:
        self.files = files
        app.update_input()

    def get(self, expand: bool = False) -> list[str]:
        files = self.files

        if expand:
            files = [utils.expand_home(f) for f in files]

        return files

    def used_tabs(self) -> list[str]:
        tabs = []
        files = self.files

        for file in files:
            if utils.is_tab_page(file):
                tab_id = utils.get_tab_id(file)
                tabs.append(tab_id)

        return tabs

    def pick_tab(self, ans: Any) -> None:
        from .display import display

        event = ans["event"] if ans else None
        used = self.used_tabs()
        display.show_tab_list(event, "file", used=used)

    def tab_picked(self, tab_id: str | None = None) -> None:
        from .display import display

        if not tab_id:
            tab_id = display.current_tab

        text = f"Tab: {tab_id}"
        self.edit_files()

        if args.browse_file_add:
            self.add_file(text)
        else:
            self.set_listbox(text)

    def browse(self) -> None:
        if args.browse_file_add:
            self.pick_file("add")
        else:
            self.pick_file()

    def clear(self) -> None:
        self.set([])

    def set_listbox(self, file: str) -> None:
        lb = self.get_listbox()

        if lb:
            lb.clear()
            lb.add_file(file)

    def get_listbox(self) -> ListBox | None:
        if isinstance(Dialog.current_listbox, ListBox):
            return Dialog.current_listbox

        return None


filecontrol = FileControl()
