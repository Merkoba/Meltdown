from __future__ import annotations

# Standard
from typing import Any, cast
import re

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
        cmds.add(app.lang("cmd_add"), lambda a: self.add_character(), no_hide=True)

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

    def add_character(self) -> None:
        def do_add(name: str) -> None:
            if not name:
                return

            text = Dialog.get_textbox()
            emoji = " 🫠"
            content = "Write how this character is.\nUsing one or multiple lines."

            pattern = re.compile(
                rf"(?i)^\[\[{re.escape(name)}\]\]([^\n]*)\n(.*?)(?=\n\[\[|\Z)",
                re.DOTALL | re.MULTILINE,
            )

            match = pattern.search(text)

            if match:
                emoji = match.group(1)
                content = match.group(2).strip()
                text = text[: match.start()] + text[match.end() :]

            template = f"[[{name}]]{emoji}\n{content}"
            new_text = f"{text}\n\n{template}"
            new_text = utils.remove_multiple_lines(new_text).strip()
            Dialog.set_textbox(new_text)
            curr = Dialog.current()

            if curr and curr.textbox:
                if hasattr(curr.textbox, "focus_end"):
                    curr.textbox.after(50, lambda: cast(Any, curr.textbox).focus_end())

        Dialog.show_input(app.lang("name") + ":", do_add)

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
/path/to/some/portrait.png

One of these is automatically added to the system prompt if the AI name matches.
You can optionally add an emoji or text after the closing bracket (e.g. [[bob]] 🥳) to automatically use it as the avatar when that character is set.

If a local or remote path is provided at any line in the description, it will be used as the portrait for that character.
Multiple portrait images can be defined, one on each line, and one will be randomly selected each time.
If a local directory is provided, all images in that directory will be used as portraits.
"""

        Dialog.show_msgbox(app.lang("title_information"), information)


characters_prompt = CharactersPrompt()
