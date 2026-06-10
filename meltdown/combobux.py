from __future__ import annotations

# Standard
import tkinter as tk
from tkinter import ttk
from typing import Any


class ComboBux(ttk.Combobox):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.values_list: list[str] = []
        self.labels_list: list[str] = []
        self.bind("<FocusOut>", lambda e: self.selection_clear())
        self.after(100, self.bind_popdown)

    def update_theme(self) -> None:
        from .app import app

        try:
            popdown = self.tk.call("ttk::combobox::PopdownWindow", self)

            self.tk.call(
                f"{popdown}.f.l",
                "configure",
                "-background",
                app.theme.combobox_background,
                "-foreground",
                app.theme.combobox_foreground,
                "-selectbackground",
                app.theme.highlight_background,
                "-selectforeground",
                app.theme.highlight_foreground,
            )
        except tk.TclError:
            pass

    def bind_popdown(self) -> None:
        try:
            popdown = self.tk.call("ttk::combobox::PopdownWindow", self)

            self.tk.call(
                "bind", popdown, "<Unmap>", self.register(self.on_unmap) + " %W"
            )
        except tk.TclError:
            pass

    def on_unmap(self, widget: str) -> None:
        try:
            popdown = self.tk.call("ttk::combobox::PopdownWindow", self)

            if widget == popdown:
                self.selection_clear()
                self.after(10, self.winfo_toplevel().focus_set)
        except tk.TclError:
            pass

    def register_items(self, items: list[tuple[str, str]]) -> None:
        self.values_list = [item[0] for item in items]
        self.labels_list = [item[1] for item in items]
        self["values"] = self.labels_list

    def get_value(self) -> str:
        label = self.get()
        index = self.label_index(label)

        if index >= 0:
            return self.values_list[index]

        return label

    def set_value(self, value: str) -> None:
        index = self.value_index(value)

        if index >= 0:
            self.set(self.labels_list[index])
        else:
            self.set(str(value))

    def value_index(self, value: str) -> int:
        for i, v in enumerate(self.values_list):
            if v == value:
                return i

        return -1

    def label_index(self, label: str) -> int:
        for i, l in enumerate(self.labels_list):
            if l == label:
                return i

        return -1
