# Standard
import re
import tkinter as tk
from typing import Any

# Libraries
from spellchecker import SpellChecker

# Modules
from .app import app
from .args import args
from .shared import shared
from .menus import Menu


class Spellcheck:
    def __init__(self) -> None:
        self.language = ""
        self.spell: SpellChecker | None = None
        self.min_length = 5

        self.language_map = {
            "english": "en",
            "spanish": "es",
            "russian": "ru",
            "italian": "it",
            "french": "fr",
            "german": "de",
            "portuguese": "pt",
        }

    def setup(self) -> None:
        lang_str = app.language_str

        if self.language == lang_str:
            return

        self.language = lang_str
        lang_code = self.language_map.get(self.language)

        if lang_code:
            self.spell = SpellChecker(language=lang_code)
        else:
            self.spell = None

    def show_menu(self, widget: Any, event: Any, index: str) -> None:
        if not self.spell:
            return

        range_start_item = widget.tag_prevrange("misspelled", f"{index}+1c")

        if not range_start_item:
            return

        range_start = range_start_item[0]
        range_end_item = widget.tag_nextrange("misspelled", range_start)

        if not range_end_item:
            return

        range_end = range_end_item[1]
        word = widget.get(range_start, range_end)
        candidates = self.spell.candidates(word)
        menu = Menu()

        if candidates:
            suggestions = [s for s in candidates if s.lower() != word.lower()]

            for suggestion in suggestions[:5]:
                menu.add(
                    suggestion,
                    command=lambda e, start=range_start, end=range_end, s=suggestion: (
                        widget.replace_word(start, end, s)
                    ),
                )
        else:
            menu.add(app.lang("no_suggestions"), disabled=True)

        menu.show(event)

    def check(self, widget: Any, mode: str = "other") -> None:
        if not self.spell:
            return

        if mode == "input":
            if not args.spellcheck_input:
                return
        elif mode == "write":
            if not args.spellcheck_write:
                return
        elif mode == "other":
            if not args.spellcheck_other:
                return

        widget.tag_remove("misspelled", "1.0", tk.END)

        widget.tag_configure(
            "misspelled", underline=True, foreground=app.theme.spellcheck_error
        )

        lines = int(widget.index(tk.END).split(".")[0])

        for line_num in range(1, lines):
            line_text = widget.get(f"{line_num}.0", f"{line_num}.end")

            for match in re.finditer(r"\b[A-Za-z]+(?:'[A-Za-z]+)?\b", line_text):
                word = match.group()
                start_pos = match.start()
                prefix = line_text[:start_pos]

                if args.command_prefix and prefix.endswith(args.command_prefix):
                    continue

                if args.variable_prefix and prefix.endswith(args.variable_prefix):
                    continue

                if word and len(word) >= self.min_length:
                    if not self.spell.known([word]):
                        start_idx = f"{line_num}.{start_pos}"
                        end_idx = f"{line_num}.{match.end()}"
                        widget.tag_add("misspelled", start_idx, end_idx)


spellcheck = Spellcheck()
