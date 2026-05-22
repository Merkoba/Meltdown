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
        self.file: EntryBox

    def fill(self) -> None:
        from .widgets import widgets

        frame_data = widgets.frame_data_file
        self.file_label = widgetutils.make_label(frame_data, "File")
        self.file = widgetutils.make_entry(frame_data)
        self.file.set_name("file")
        frame_data.expand()
        widgets.file = self.file
        self.file.bind_mousewheel()
        ToolTip(self.file_label, tips["file"])
        ToolTip(self.file, tips["file"])

        self.clear_button = widgetutils.make_button(frame_data, "X", self.clear)
        ToolTip(self.clear_button, tips["clear_file_button"])

        self.tab_button = widgetutils.make_button(frame_data, "T", self.pick_tab)
        ToolTip(self.tab_button, tips["tab_file_button"])

        self.recent_files_button = widgetutils.make_button(
            frame_data, "R", lambda: self.show_recent()
        )

        ToolTip(self.recent_files_button, tips["recent_files_button"])

        self.edit_file_button = widgetutils.make_button(
            frame_data, "W", lambda: self.edit_file()
        )

        ToolTip(self.edit_file_button, tips["edit_file_button"])

        self.open_file_button = widgetutils.make_button(
            frame_data, "O", lambda: self.open_file()
        )

        ToolTip(self.open_file_button, tips["open_file_button"])

        self.pick_file_button = widgetutils.make_button(
            frame_data, "Pick", lambda: self.pick_file()
        )

        ToolTip(self.pick_file_button, tips["pick_file_button"])

        self.add_file_button = widgetutils.make_button(
            frame_data, "Add", lambda: self.pick_file("add")
        )

        ToolTip(self.add_file_button, tips["add_file_button"])

        if args.drag_and_drop:
            self.file.drop_target_register(DND_FILES)  # type: ignore
            self.file.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.file.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.file.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

    def bind(self) -> None:
        self.file.bind("<Button-3>", lambda e: self.show_menu(e))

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
        joint = ";".join(files)
        self.set(joint)

    def edit_file(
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
            text = self.file_lines()

        Dialog.show_textbox(
            "input",
            "One file per line",
            lambda a: action(a),
            on_right_click=on_right_click,
            value=text,
            start_maximized=maxed,
            ok_label="Ok",
        )

    def get_files(self) -> list[str]:
        return list(filter(None, map(str.strip, self.get().split(";"))))

    def file_lines(self) -> str:
        return "\n".join(self.get_files())

    def format_files(self, text: str) -> str:
        files = list(filter(None, map(str.strip, text.split("\n"))))
        return ";".join(dict.fromkeys(files))

    def set(self, text: str, show: bool = True) -> None:
        self.file.set_text(text)
        self.file.move_to_end()

        if text and show:
            self.show_frame()

    def get(self) -> str:
        return self.file.get().strip()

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

    def apply_history(self, inputs: list[str]) -> None:
        text = inputs[self.history_index]
        self.set(text)
        self.file.focus_end()

    def get_history_list(self) -> list[str]:
        return files.get_list("files")

    def history_up(self) -> None:
        files = self.get_history_list()

        if not files:
            return

        if self.history_index == -1:
            self.history_index = 0
        else:
            if self.history_index == len(files) - 1:
                self.clear()
                return

            self.history_index = (self.history_index + 1) % len(files)

        self.apply_history(files)

    def history_down(self) -> None:
        files = self.get_history_list()

        if not files:
            return

        if self.history_index == -1:
            self.history_index = len(files) - 1
        else:
            if self.history_index == 0:
                self.clear()
                return

            self.history_index = (self.history_index - 1) % len(files)

        self.apply_history(files)

    def clear(self) -> None:
        self.file.clear()
        self.reset_history_index()

    def reset_history_index(self) -> None:
        self.history_index = -1

    def pick_tab(self, event: Any) -> None:
        from .display import display

        display.show_tab_list(event, "file")

    def tab_picked(self, tab_id: str | None = None) -> None:
        from .display import display

        if not tab_id:
            tab_id = display.current_tab

        self.set(f"Tab: {tab_id}")

    def show_frame(self) -> None:
        app.show_frame("file")

    def hide_frame(self) -> None:
        app.hide_frame("file")

    def parse_drop_files(self, data: Any) -> list[str]:
        if isinstance(data, list):
            return [str(f) for f in data]

        # Match either {path with spaces} or path_without_spaces
        matches = re.findall(r'\{([^}]*)\}|(\S+)', str(data))
        return [m[0] or m[1] for m in matches if m[0] or m[1]]

    def on_drop(self, event: Any) -> str:
        paths = self.parse_drop_files(event.data)

        if not paths:
            return "break"

        if args.drop_file_add:
            for path in paths:
                self.add_file(path)
        else:
            joint = ";".join(paths)
            self.set(joint)

        return "break"


filecontrol = FileControl()
