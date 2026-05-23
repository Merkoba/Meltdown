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
from .dialogs import Dialog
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
                self.set(file)

    def add_file(self, file: str) -> None:
        files = self.get_files()

        if file in files:
            return

        files.append(file)
        joint = "\n".join(files)
        self.set(joint)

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
                    textbox.insert_text(item)
                    textbox.focus_set()

                utils.fill_recent(menu, items, text, cmd)

            menu.show(event)

        def action(ans: dict[str, Any]) -> None:
            fmt = self.format_files(text=ans["text"])
            self.set(fmt)

        if not text:
            text = self.files

        Dialog.show_textbox(
            "input",
            "One file per line",
            lambda a: action(a),
            on_right_click=on_right_click,
            value=text,
            start_maximized=maxed,
            ok_label="Ok",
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
        self.text = text

    def get(self) -> str:
        return self.text

    def recent_action(self, path: str) -> None:
        if args.recent_file_add:
            self.add_file(path)
        else:
            self.set(path)

    def show_context(self, event: Any = None, only_items: bool = False) -> None:
        from .widgets import widgets

        widgets.show_menu_items(
            "file",
            "files",
            lambda p: self.recent_action(p),
            event,
            only_items=only_items,
            alt_cmd=lambda m: self.forget(m, event),
        )

    def forget(self, text: str, event: Any) -> None:
        files.remove_file(text)
        self.show_context(event)

    def show_recent(self) -> None:
        self.show_context(only_items=True)

    def show_menu(self, event: Any = None) -> None:
        self.show_context(event)

    def open_file(self) -> None:
        fls = self.get_files()

        if not fls:
            return

        file = fls[0]
        file = utils.expand_home(file)

        if not file:
            files.open_last_file()
            return

        app.open_generic(file)

    def pick_tab(self, event: Any) -> None:
        from .display import display

        display.show_tab_list(event, "file")

    def tab_picked(self, tab_id: str | None = None) -> None:
        from .display import display

        if not tab_id:
            tab_id = display.current_tab

        self.set(f"Tab: {tab_id}")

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


filecontrol = FileControl()
