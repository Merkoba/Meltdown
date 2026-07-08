from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .args import args
from .utils import utils
from .config import config
from .menus import Menu
from .dialogs import Dialog, Commands
from .textbox import TextBox
from .files import files


class CharactersPrompt:
    def write(self, maxed: bool = False) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_info())

        Dialog.show_textbox(
            "characters",
            app.lang("title_characters"),
            lambda a: self.action(a),
            value=config.characters,
            start_maximized=maxed,
            on_right_click=self.on_right_click,
            commands=cmds,
        )

    def action(self, ans: dict[str, Any]) -> None:
        config.set("characters", ans["text"].strip())

    def on_right_click(self, event: Any, textbox: TextBox) -> None:
        menu = Menu()
        text = textbox.get_text()
        menu.add(text=app.lang("ctx_copy"), command=lambda e: textbox.copy())
        menu.add(text=app.lang("ctx_paste"), command=lambda e: textbox.paste())

        if text:
            menu.add(text=app.lang("ctx_clear"), command=lambda e: textbox.clear())

        if text != config.get_default("characters"):
            menu.add(text=app.lang("cmd_reset"), command=lambda e: self.reset(textbox))

        items = files.get_list("characters")[: args.max_list_items]

        if items:

            def cmd(s: str) -> None:
                config.set("characters", s)
                textbox.set_text(s)
                textbox.focus_end()

            def forget(s: str) -> None:
                files.remove_characters(s)
                self.on_right_click(event, textbox)

            utils.fill_recent(menu, items, text, cmd, alt_cmd=lambda s: forget(s))

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        config.reset_one("characters")
        value = config.get_default("characters")
        textbox.set_text(value)
        textbox.focus_end()

    def show_info(self) -> None:
        information = """You can define characters here.

This is personality attached to each name you use for the AI.

For example:

[[melt]] 🫠
a gentleman and a scholar
sometimes makes puns about glue

[[woody]]
likes to insert random japanese words
uses multiple ?? and !! for emphasis

One of these is automatically added to the system prompt if the AI name matches.
You can optionally add an emoji or text after the closing bracket (e.g. [[bob]] 🥳) to automatically use it as the avatar when that character is set.
"""

        Dialog.show_msgbox(app.lang("title_information"), information)


characters_prompt = CharactersPrompt()
