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
from .datamanager import datamanager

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
            clean_word = self.clean(self.word)

            if (not self.match) and (match.lower() == clean_word.lower()):
                if len(self.matches) == 1:
                    return

                self.index += 1
                action()
                return

            missing = match[len(clean_word) :]

            if self.match:
                self.widget.delete_text(self.pos, len(self.missing))

            if missing:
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
        data = datamanager.get()
        self.registered_words = data.get("autocomplete_words", [])

    def register_word(self, word: str) -> None:
        self.load_registered_words()

        if word not in self.registered_words:
            self.registered_words.append(word)
            data = datamanager.get()
            data["autocomplete_words"] = self.registered_words
            datamanager.save(data)

    def is_script_context(self, text_to_caret: str, last_space_pos: int) -> bool:
        """Check whether the caret is positioned at the script name argument of /script."""
        if last_space_pos < 0:
            return False

        prefix = args.command_prefix

        if not prefix:
            return False

        before_word = text_to_caret[:last_space_pos].strip()

        if not before_word:
            return False

        tokens = before_word.split()
        script_cmd = f"{prefix}script"

        if tokens[-1] != script_cmd:
            return False

        if len(tokens) == 1:
            return True

        return tokens[-2] == args.andchar

    def get_matches(self, text: str) -> None:
        from .inputcontrol import inputcontrol
        from .scripts import scripts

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

        if self.is_script_context(text_to_caret, last_space_pos):
            self.word = word
            word_lower = word.lower()

            for name in scripts.get_detected_scripts():
                if name.lower().startswith(word_lower):
                    self.matches.append(name)

            return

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
        # Prefixes are configurable, they can be empty or longer than one char
        for prefix in (args.command_prefix, args.variable_prefix):
            if prefix and text.startswith(prefix):
                return text[len(prefix) :]

        return text


autocomplete = AutoComplete()
