from __future__ import annotations

# Standard
import tkinter as tk

# Modules
from .args import args
from .config import config
from .inputcontrol import inputcontrol
from .commands import commands
from .utils import utils
from .entrybox import EntryBox
from .textbox import TextBox
from .variables import variables
from .inputcontrol import InputBox


InputWidget = EntryBox | TextBox | InputBox | None


class AutoComplete:
    def __init__(self) -> None:
        self.index = 0
        self.matches: list[str] = []
        self.match = ""
        self.word = ""
        self.pos = 0
        self.missing = ""
        self.widget: InputWidget
        self.last_caret_pos: str = ""
        self.registered_words: list[str] = []
        self.loaded_registered_words = False

    def check(self, widget: InputWidget = None) -> None:
        try:
            self.do_check(widget=widget)
        except BaseException as e:
            utils.error(e)

    def do_check(self, widget: InputWidget = None) -> None:
        if not widget:
            self.widget = inputcontrol.input
        else:
            self.widget = widget

        if not self.widget:
            return

        s_caret_pos = str(self.widget.index(tk.INSERT))

        if hasattr(self, "last_caret_pos"):
            if self.matches and (s_caret_pos != self.last_caret_pos):
                self.reset()

        if isinstance(self.widget, (TextBox, InputBox)):
            insert_line = s_caret_pos.split(".")[0]
            text = self.widget.get(f"{insert_line}.0", f"{insert_line}.end")
        else:
            text = self.widget.get_text()

        if not self.matches:
            self.get_matches(text)

        def action() -> None:
            if not self.widget:
                return

            if not isinstance(self.widget, (EntryBox, InputBox, TextBox)):
                return

            if self.index >= len(self.matches):
                self.index = 0

            match = self.matches[self.index]
            input_text = text[1:]

            if match == input_text:
                if len(self.matches) == 1:
                    return

                self.index += 1
                action()
                return

            missing = match[len(self.clean(self.word)) :]

            if self.match:
                self.widget.delete_text(self.pos, len(self.missing))

            self.widget.insert_text(missing, index=self.pos, add_space=True)
            self.index += 1
            self.match = match
            self.missing = missing
            self.last_caret_pos = str(self.widget.index(tk.INSERT))

        if self.matches:
            action()

    def reset(self) -> None:
        self.matches = []
        self.match = ""
        self.missing = ""
        self.index = 0
        self.pos = 0

    def load_registered_words(self) -> None:
        if self.loaded_registered_words:
            return

        self.loaded_registered_words = True
        from .files import files
        from .paths import paths

        if not paths.data.exists():
            return

        try:
            data = files.load(paths.data)
            self.registered_words = data.get("autocomplete_words", [])
        except Exception:
            pass

    def register_word(self, word: str) -> None:
        from .files import files
        from .paths import paths

        self.load_registered_words()

        if word not in self.registered_words:
            self.registered_words.append(word)

            try:
                data = files.load(paths.data)
            except Exception:
                data = {}

            data["autocomplete_words"] = self.registered_words
            files.save(paths.data, data)

    def get_matches(self, text: str) -> None:
        from .inputcontrol import inputcontrol

        if not text:
            return

        if not self.widget:
            return

        self.reset()
        s_caret_pos = str(self.widget.index(tk.INSERT))

        if "." in s_caret_pos:
            s_caret_pos = s_caret_pos.split(".")[1]

        self.pos = int(s_caret_pos)
        text_to_caret = text[: self.pos]
        last_space_pos = text_to_caret.rfind(" ")
        word = text_to_caret[last_space_pos + 1 : self.pos]

        if not word:
            return

        self.word = word

        if commands.is_command(word):
            word = self.clean(word)

            for key in commands.cmdkeys:
                if key.startswith(word):
                    self.matches.append(key)
        elif variables.is_variable(word):
            word = self.clean(word)

            for key in variables.variables:
                if key.startswith(word):
                    self.matches.append(key)
        else:
            self.load_registered_words()

            for key in vars(config):
                if key.startswith(word) and key not in self.matches:
                    self.matches.append(key)

            for key in vars(args):
                if key.startswith(word) and key not in self.matches:
                    self.matches.append(key)

            for w in self.registered_words:
                if w.startswith(word) and w not in self.matches:
                    self.matches.append(w)

            for w in inputcontrol.autocomplete:
                if w.startswith(word) and w not in self.matches:
                    self.matches.append(w)

    def clean(self, text: str) -> str:
        if text.startswith(args.command_prefix):
            return text[1:]

        if text.startswith(args.variable_prefix):
            return text[1:]

        return text


autocomplete = AutoComplete()
