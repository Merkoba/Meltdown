from __future__ import annotations

# Standard
from typing import Any

# Modules
from .args import args
from .config import config
from .utils import utils
from .menus import Menu
from .dialogs import Dialog
from .textbox import TextBox


class FragmentsPrompt:
    def write(self, text: str | None = None, maxed: bool = False) -> None:
        if text:
            config.set("fragments", text)
            return

        Dialog.show_textbox(
            "fragments",
            "Fragments",
            lambda a: self.action(a),
            value=config.fragments,
            start_maximized=maxed,
            on_right_click=self.on_right_click,
        )

    def action(self, ans: dict[str, Any]) -> None:
        config.set("fragments", ans["text"])

    def on_right_click(self, event: Any, textbox: TextBox) -> None:
        menu = Menu()
        text = textbox.get_text()
        menu.add(text="Copy", command=lambda e: textbox.copy())
        menu.add(text="Paste", command=lambda e: textbox.paste())

        if text:
            menu.add(text="Clear", command=lambda e: textbox.clear())

        if text != config.get_default("fragments"):
            menu.add(text="Reset", command=lambda e: self.reset(textbox))

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        value = config.get_default("fragments")

        if value:
            textbox.set_text(value)
            config.reset_one("fragments")

        textbox.focus_end()


fragments_prompt = FragmentsPrompt()