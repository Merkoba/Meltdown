from __future__ import annotations

# Standard
import tkinter as tk
from typing import Any

# Modules
from .utils import utils
from .spellcheck import spellcheck


class TextInput(tk.Text):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        from .changes import Changes

        super().__init__(*args, **kwargs)
        self.changes = Changes(self)

    def get_selected_text(self, widget: tk.Text | None = None) -> str:
        if not widget:
            widget = self

        try:
            start = widget.index(tk.SEL_FIRST)
            end = widget.index(tk.SEL_LAST)
            return widget.get(start, end)
        except tk.TclError:
            return ""

    def deselect_all(self) -> None:
        self.tag_remove("sel", "1.0", tk.END)

    def to_bottom(self) -> None:
        self.yview_moveto(1.0)

    def select_all(self) -> str:
        self.tag_add("sel", "1.0", tk.END)
        return "break"

    def replace_word(self, start: str, end: str, new_word: str) -> None:
        yview = self.yview()
        self.delete(start, end)
        self.insert(start, new_word)

        do_spellcheck = getattr(self, "spellcheck", True)
        if do_spellcheck:
            spellcheck.check(self)

        if hasattr(self, "changes"):
            self.changes.on_change()

        self.yview_moveto(yview[0])

    def change_value(self) -> str:
        if hasattr(self, "get_text"):
            return self.get_text()

        return self.get("1.0", tk.END)

    def focus_end(self) -> None:
        self.focus_set()
        self.mark_set(tk.INSERT, tk.END)
        self.see(tk.END)

    def paste(self) -> str:
        try:
            text = utils.get_paste()

            if not text:
                return "break"

            if hasattr(self, "changes"):
                self.changes.on_change_now()

            if self.get_selected_text():
                start = self.index(tk.SEL_FIRST)
                end = self.index(tk.SEL_LAST)
                self.mark_set(tk.INSERT, start)
                self.delete(start, end)

            self.insert(tk.INSERT, text)
            self.focus_set()
            self.see(tk.INSERT)

            if hasattr(self, "changes"):
                self.changes.on_change_now()
        except tk.TclError:
            pass

        return "break"

    def get_text(self) -> str:
        text = self.get("1.0", tk.END).strip()
        return utils.remove_multiple_lines(text).strip()
