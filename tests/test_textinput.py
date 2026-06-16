from __future__ import annotations

# Standard
import tkinter as tk
import unittest

# Modules
from meltdown import textinput
from meltdown.textinput import TextInput


class FakeChanges:
    def __init__(self) -> None:
        self.count = 0
        self.count_now = 0

    def on_change(self) -> None:
        self.count += 1

    def on_change_now(self) -> None:
        self.count_now += 1


class FakeTextInput:
    def __init__(self, text: str, selection: tuple[int, int] | None) -> None:
        self.text = text
        self.selection = selection
        self.insert_mark = 0
        self.changes = FakeChanges()
        self.focused = False
        self.seen = ""

    def get_selected_text(self) -> str:
        if not self.selection:
            return ""

        start, end = self.selection
        return self.text[start:end]

    def index(self, index: str) -> int:
        if index == tk.SEL_FIRST:
            if not self.selection:
                raise tk.TclError

            return self.selection[0]

        if index == tk.SEL_LAST:
            if not self.selection:
                raise tk.TclError

            return self.selection[1]

        if index == tk.INSERT:
            return self.insert_mark

        return int(index)

    def mark_set(self, mark: str, index: int) -> None:
        if mark == tk.INSERT:
            self.insert_mark = index

    def delete(self, start: int, end: int) -> None:
        self.text = self.text[:start] + self.text[end:]
        self.selection = None
        self.insert_mark = start

    def insert(self, index: str, text: str) -> None:
        if index == tk.INSERT:
            insert_index = self.insert_mark
        else:
            insert_index = int(index)

        self.text = self.text[:insert_index] + text + self.text[insert_index:]
        self.insert_mark = insert_index + len(text)

    def focus_set(self) -> None:
        self.focused = True

    def see(self, index: str) -> None:
        self.seen = index


class TextInputTest(unittest.TestCase):
    def test_paste_replaces_selected_text(self) -> None:
        widget = FakeTextInput("hello old world", (6, 9))
        get_paste = textinput.utils.get_paste
        textinput.utils.get_paste = lambda: "new"

        try:
            result = TextInput.paste(widget)  # type: ignore[arg-type]
        finally:
            textinput.utils.get_paste = get_paste

        self.assertEqual(result, "break")
        self.assertEqual(widget.text, "hello new world")
        self.assertEqual(widget.insert_mark, 9)
        self.assertEqual(widget.changes.count, 0)
        self.assertEqual(widget.changes.count_now, 2)


if __name__ == "__main__":
    unittest.main()
