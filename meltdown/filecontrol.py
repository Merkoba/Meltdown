from __future__ import annotations

# Standard
import re
from typing import Any
import tkinter as tk

# Modules
from .app import app
from .args import args
from .utils import utils
from .files import files
from .dialogs import Dialog, Commands
from .menus import Menu


class FileControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.files = ""

    def pick_file(self, mode: str = "normal") -> None:
        from .widgets import widgets

        initial_dir = widgets.get_dir(None, "files")
        files = app.pick_files("Load File(s)", initial_dir)

        for file in files:
            if mode == "add":
                self.add_file(file)
            else:
                self.set_textbox(file)

    def add_file(self, file: str) -> None:
        files = self.get_files()

        if file in files:
            return

        files.append(file)
        joint = "\n".join(files)
        self.set_textbox(joint)

    def edit_files(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:
        from .listbox import ListBox

        def on_right_click(event: Any, listbox: ListBox) -> None:
            menu = Menu()

            current_files = listbox.get_files()

            def paste() -> None:
                paste_text = utils.get_paste()
                if paste_text:
                    existing = listbox.get_files()
                    for line in paste_text.split('\n'):
                        line = line.strip()
                        if line and line not in existing:
                            listbox.add_file(line)
                            existing.append(line)

            menu.add(text="Paste", command=lambda e: paste())

            if current_files:
                menu.add(text="Clear", command=lambda e: listbox.clear())

            inputs = files.get_list("files")
            items = inputs[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    if item not in listbox.get_files():
                        listbox.add_file(item)

                utils.fill_recent(menu, items, "\n".join(current_files), cmd)

            menu.show(event)

        def action(ans: dict[str, Any]) -> None:
            self.set("\n".join(ans.get("files", [])))

        if not text:
            text = self.files

        cmds = Commands()
        cmds.add("Browse", lambda e: self.browse(), no_hide=True)
        cmds.add("Tab", self.pick_tab, no_hide=True)

        file_list = [f.strip() for f in text.split("\n") if f.strip()]

        Dialog.show_listbox(
            "files",
            "Files or Tabs for Context",
            lambda a: action(a),
            files=file_list,
            ok_label="Ok",
            commands=cmds,
        )

        listbox = Dialog.current_listbox
        if listbox:
            def bind_rc(w: tk.Widget) -> None:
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

            listbox.add_file = new_add_file

            for item in listbox.items:
                bind_rc(item)
                for child in item.winfo_children():
                    bind_rc(child)

    def get_files(self, expand: bool = False) -> list[str]:
        files = list(filter(None, map(str.strip, self.files.split("\n"))))

        if expand:
            files = [utils.expand_home(f) for f in files]

        return files

    def format_files(self, text: str) -> str:
        files = list(filter(None, map(str.strip, text.split("\n"))))
        return "\n".join(dict.fromkeys(files))

    def set(self, text: str) -> None:
        self.files = text
        app.update_input()

    def get(self) -> str:
        return self.files.strip()

    def pick_tab(self, ans: Any) -> None:
        from .display import display

        display.show_tab_list(ans["event"], "file")

    def tab_picked(self, tab_id: str | None = None) -> None:
        from .display import display

        if not tab_id:
            tab_id = display.current_tab

        text = f"Tab: {tab_id}"
        self.set_textbox(text)

    def parse_drop_files(self, data: Any) -> list[str]:
        if isinstance(data, list):
            return [str(f) for f in data]

        # Match either {path with spaces} or path_without_spaces
        matches = re.findall(r"\{([^}]*)\}|(\S+)", str(data))
        return [m[0] or m[1] for m in matches if m[0] or m[1]]

    def on_drop(self, event: Any) -> str:
        paths = self.parse_drop_files(event.data)

        if not paths:
            return "break"

        if args.drop_file_add:
            for path in paths:
                self.add_file(path)
        else:
            joint = "\n".join(paths)
            self.set(joint)

        return "break"

    def browse(self) -> None:
        if args.browse_file_add:
            self.pick_file("add")
        else:
            self.pick_file()

    def clear(self) -> None:
        self.set("")

    def set_textbox(self, text: str) -> None:
        if Dialog.current_textbox:
            Dialog.current_textbox.space_item(text)  # type: ignore


filecontrol = FileControl()
