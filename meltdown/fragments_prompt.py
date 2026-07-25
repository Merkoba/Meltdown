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


class FragmentsPrompt:
    def write(self, maxed: bool = False) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_info())
        cmds.add(app.lang("cmd_add"), lambda a: self.add_fragment(), no_hide=True)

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

    def add_fragment(self) -> None:
        def do_add(name: str) -> None:
            if not name:
                return

            text = Dialog.get_textbox()
            content = "Add the content here.\nUsing one or multiple lines."

            pattern = re.compile(
                rf"(?i)^\[\[{re.escape(name)}\]\][^\n]*\n(.*?)(?=\n\[\[|\Z)",
                re.DOTALL | re.MULTILINE,
            )

            match = pattern.search(text)

            if match:
                content = match.group(1).strip()
                text = text[: match.start()] + text[match.end() :]

            template = f"[[{name}]]\n{content}"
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
        information = """Fragments are extra instructions you can inject.

For instance if you want to keep a generic and neutral system prompt, but sometimes you make coding questions, you can inject the 'code' fragment by using {{code}}.

For instance a prompt can look like:

{{code}} show me an example of recursion

This will use the default system prompt but will append what you defined under [[code]] in the Fragments editor.

You can inject multiple fragments in the same prompt.

Fragments can also be added to the System Prompt and Characters."""

        Dialog.show_msgbox(app.lang("title_information"), information)


fragments_prompt = FragmentsPrompt()
