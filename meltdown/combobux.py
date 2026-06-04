from __future__ import annotations

# Standard
from tkinter import ttk
from typing import Any


class ComboBux(ttk.Combobox):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.values_list: list[str] = []
        self.labels_list: list[str] = []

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
