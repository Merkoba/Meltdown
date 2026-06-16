from __future__ import annotations

# Standard
import tkinter as tk
from typing import Any

# Modules
from .app import app
from .config import config


class Changes:
    def __init__(self, widget: Any) -> None:
        self.widget = widget
        self.changes_delay = config.changes_delay
        self.changes_after = ""
        self.changes: list[Any] = [("", None)]
        self.changes_index = 0

        widget.bind("<Control-KeyPress-z>", lambda e: self.undo())
        widget.bind("<Control-KeyPress-Z>", lambda e: self.undo())
        widget.bind("<Control-Shift-KeyPress-z>", lambda e: self.redo())
        widget.bind("<Control-Shift-KeyPress-Z>", lambda e: self.redo())

    def apply_change(self, item: Any) -> None:
        if isinstance(item, tuple):
            text, index = item
        else:
            text = item
            index = None

        self.widget.set_text(text, on_change=False)

        if index is not None:
            if hasattr(self.widget, "mark_set"):
                self.widget.mark_set(tk.INSERT, index)
            elif hasattr(self.widget, "icursor"):
                self.widget.icursor(index)

        if hasattr(self.widget, "see"):
            self.widget.see(tk.INSERT)
        elif hasattr(self.widget, "xview"):
            try:
                self.widget.xview(tk.INSERT)
            except Exception:
                pass

    def undo(self) -> str:
        self.changes_index -= 1

        if self.changes_index < 0:
            self.changes_index = 0
            return "break"

        self.apply_change(self.changes[self.changes_index])
        return "break"

    def redo(self) -> str:
        self.changes_index += 1

        if self.changes_index >= len(self.changes):
            self.changes_index = len(self.changes) - 1
            return "break"

        self.apply_change(self.changes[self.changes_index])
        return "break"

    def on_change(self) -> None:
        if self.changes_after:
            app.root.after_cancel(self.changes_after)

        self.changes_after = app.root.after(
            self.changes_delay, lambda: self.do_on_change()
        )

    def on_change_now(self) -> None:
        if self.changes_after:
            app.root.after_cancel(self.changes_after)
            self.changes_after = ""

        self.do_on_change()

    def do_on_change(self) -> None:
        self.changes_after = ""

        if not self.widget.winfo_exists():
            return

        text = self.widget.change_value()
        current_item = self.changes[self.changes_index]

        current_text = (
            current_item[0] if isinstance(current_item, tuple) else current_item
        )

        if current_text == text:
            return

        try:
            index = self.widget.index(tk.INSERT)
        except Exception:
            index = None

        self.changes = self.changes[: self.changes_index + 1]
        self.changes.append((text, index))

        if len(self.changes) > config.max_changes:
            self.changes = self.changes[-config.max_changes :]

        self.changes_index = len(self.changes) - 1
