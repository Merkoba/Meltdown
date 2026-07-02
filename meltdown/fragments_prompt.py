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


class FragmentsPrompt:
    def write(self, maxed: bool = False) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_info())

        Dialog.show_textbox(
            "fragments",
            app.lang("title_fragments"),
            lambda a: self.action(a),
            value=config.fragments,
            start_maximized=maxed,
            on_right_click=self.on_right_click,
            commands=cmds,
        )

    def action(self, ans: dict[str, Any]) -> None:
        config.set("fragments", ans["text"].strip())

    def on_right_click(self, event: Any, textbox: TextBox) -> None:
        menu = Menu()
        text = textbox.get_text()
        menu.add(text=app.lang("ctx_copy"), command=lambda e: textbox.copy())
        menu.add(text=app.lang("ctx_paste"), command=lambda e: textbox.paste())

        if text:
            menu.add(text=app.lang("ctx_clear"), command=lambda e: textbox.clear())

        if text != config.get_default("fragments"):
            menu.add(text=app.lang("cmd_reset"), command=lambda e: self.reset(textbox))

        items = files.get_list("fragments")[: args.max_list_items]

        if items:

            def cmd(s: str) -> None:
                config.set("fragments", s)
                textbox.set_text(s)
                textbox.focus_end()

            def forget(s: str) -> None:
                files.remove_fragments(s)
                self.on_right_click(event, textbox)

            utils.fill_recent(menu, items, text, cmd, alt_cmd=lambda s: forget(s))

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        config.reset_one("fragments")
        value = config.get_default("fragments")
        textbox.set_text(value)
        textbox.focus_end()

    def show_info(self) -> None:
        information = """Fragments are pieces of the system prompt you can inject.

For instance if you want to keep a generic and neutral system prompt, but sometimes you make coding questions, you can inject the 'code' fragment by using [[code]].

For instance a prompt can look like:

[[code]] show me an example of recursion

This will use the default system prompt but will append what you defined under [[code]] in the Fragments editor.

You can inject multiple fragments in the same prompt.

Fragments can also be added to the System Prompt."""

        Dialog.show_msgbox(
            app.lang("title_information"), information
        )


fragments_prompt = FragmentsPrompt()
