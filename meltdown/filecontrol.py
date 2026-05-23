from __future__ import annotations

# Standard
import re
from typing import Any

# Libraries
from tkinterdnd2 import DND_FILES  # type: ignore

# Modules
from .app import app
from .args import args
from .utils import utils
from .tooltips import ToolTip
from .entrybox import EntryBox
from .widgetutils import widgetutils
from .tips import tips
from .files import files
from .filepicker import FilePicker
from .dialogs import Dialog, Commands
from .menus import Menu


class FileControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.files = ""

    def pick_file(self, mode: str = "normal") -> None:
        from .widgets import widgets

        initial_dir = widgets.get_dir(None, "files")
        file = FilePicker.create("Load File", initial_dir)

        if file:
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
        from .textbox import TextBox

        def on_right_click(event: Any, textbox: TextBox) -> None:
            menu = Menu()

            text = textbox.get_text()
            menu.add(text="Copy", command=lambda e: textbox.copy())
            menu.add(text="Paste", command=lambda e: textbox.paste())

            if text:
                menu.add(text="Clear", command=lambda e: textbox.clear())

            inputs = files.get_list("files")
            items = inputs[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    textbox.space_item(item)

                utils.fill_recent(menu, items, text, cmd)

            menu.show(event)

        def action(ans: dict[str, Any]) -> None:
            self.set(ans["text"])

        if not text:
            text = self.files

        cmds = Commands()
        cmds.add("Browse", lambda e: self.browse(), no_hide=True)
        cmds.add("Tab", self.pick_tab, no_hide=True)

        Dialog.show_textbox(
            "input",
            "One file per line",
            lambda a: action(a),
            on_right_click=on_right_click,
            value=text,
            start_maximized=maxed,
            ok_label="Ok",
            spellcheck=False,
            commands=cmds,
        )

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
            Dialog.current_textbox.space_item(text)


filecontrol = FileControl()
