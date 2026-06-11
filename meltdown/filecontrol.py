from __future__ import annotations

# Standard
from typing import Any
import tkinter as tk
from pathlib import Path
from collections.abc import Callable

# Modules
from .app import app
from .args import args
from .utils import utils
from .files import files
from .dialogs import Dialog, Commands
from .filebox import FileBox


class FileControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.files: list[str] = []
        self.dialog: Dialog | None = None

    def pick_file(self, mode: str = "normal") -> None:
        from .widgets import widgets

        initial_dir = widgets.get_dir(None, "files")
        files = app.pick_files(app.lang("load_files"), initial_dir)

        if not files:
            return

        self.edit_files()

        for file in files:
            if mode == "add":
                self.add_file(file)
            else:
                self.set_filebox(file)

    def add_file(self, file: str | Path) -> None:
        file = str(file)
        box = self.get_filebox()

        if box:
            box.add_file(file)  # type: ignore

    def edit_files(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:

        def on_right_click(event: Any, filebox: FileBox) -> None:
            target_item: tk.Widget | None = filebox.get_item_frame(event.widget)

            if target_item not in filebox.items:
                target_item = None

            def cmd(item: str) -> None:
                if target_item:
                    filebox.add_file(item, replace_item=target_item)  # type: ignore
                elif item not in filebox.get_files():
                    filebox.add_file(item)

            self.show_context(event, mode="full", cmd=cmd)

        def recent_model_cmd(ans: Any = None) -> None:
            self.show_context(ans["event"], mode="items", target=ans["modelbox"])

        cmds = Commands()
        cmds.add(app.lang("cmd_browse"), lambda e: self.browse(), no_hide=True)
        cmds.add(app.lang("cmd_tab"), self.pick_tab, no_hide=True)
        cmds.add(app.lang("cmd_recent"), recent_model_cmd, no_hide=True)
        file_list = self.get()

        d = Dialog.show_filebox(
            "files",
            app.lang("title_files"),
            files=file_list,
            commands=cmds,
            start_maximized=maxed,
        )

        if d:
            self.dialog = d

        filebox = self.get_filebox()

        if isinstance(filebox, FileBox):

            def bind_rc(w: tk.Widget | tk.Toplevel) -> None:
                w.bind("<Button-3>", lambda e: on_right_click(e, filebox))

            bind_rc(filebox)
            bind_rc(filebox.canvas)
            bind_rc(filebox.inner_frame)
            orig_add_file = filebox.add_file

            def new_add_file(
                file_path: str, replace_item: tk.Frame | None = None
            ) -> None:
                orig_add_file(file_path, replace_item=replace_item)

                for item in filebox.items:
                    bind_rc(item)

                    for child in item.winfo_children():
                        bind_rc(child)

            filebox.add_file = new_add_file  # type: ignore[method-assign]

            for item in filebox.items:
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
                tab_id, _tab_mode = utils.extract_tab_page(file)
                tabs.append(tab_id)

        return tabs

    def pick_tab(self, ans: Any) -> None:
        from .display import display

        event = ans["event"] if ans else None
        used = self.used_tabs()
        display.show_tab_list(event, "file", used=used)

    def tab_picked(
        self, tab_id: str | None = None, background: bool = False, mode: str = "normal"
    ) -> None:
        from .display import display

        if not tab_id:
            tab_id = display.current_tab

        tab = display.get_tab(tab_id)

        if not tab:
            return

        if mode == "normal":
            text = f"Tab: {tab.conversation_id}"
        else:
            text = f"Tab: {tab.conversation_id} ({mode})"

        if background:
            if text not in self.files:
                self.files.append(text)
                app.update_input()

            return

        self.edit_files()

        if args.browse_file_add:
            self.add_file(text)
        else:
            self.set_filebox(text)

    def browse(self) -> None:
        if args.browse_file_add:
            self.pick_file("add")
        else:
            self.pick_file()

    def clear(self) -> None:
        box = self.get_filebox()

        if box:
            box.clear()  # type: ignore
        else:
            self.set([])

    def set_filebox(self, file: str) -> None:
        box = self.get_filebox()

        if box:
            box.clear()  # type: ignore
            box.add_file(file)  # type: ignore

    def get_filebox(self) -> tk.Widget | None:
        dialog = Dialog.get_by_id("files")

        if dialog and dialog.filebox:
            return dialog.filebox

        return None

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
            cmd = lambda f: self.add_file(f)

        if not alt_cmd:
            alt_cmd = lambda f: self.forget(f, event)

        widgets.show_menu_items(
            "files",
            "files",
            cmd,
            event,
            alt_cmd=alt_cmd,
            target=target,
            mode=mode,
            ignore=self.get(),
        )

    def forget(self, f: str, event: Any) -> None:
        files.remove_file(f)

    def update_theme(self) -> None:
        box = self.get_filebox()

        if box and hasattr(box, "update_theme"):
            box.update_theme()  # pyright: ignore[reportAttributeAccessIssue]

    def hide_filebox(self) -> None:
        box = self.get_filebox()

        if box:
            box.hide()  # type: ignore


filecontrol = FileControl()
