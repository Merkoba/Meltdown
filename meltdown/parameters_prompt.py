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


class ParametersPrompt:
    def write(self, maxed: bool = False) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_info())

        Dialog.show_textbox(
            "parameters",
            app.lang("title_parameters"),
            lambda a: self.action(a),
            value=config.parameters,
            start_maximized=maxed,
            on_right_click=self.on_right_click,
            commands=cmds,
        )

    def action(self, ans: dict[str, Any]) -> None:
        config.set("parameters", ans["text"].strip())

    def on_right_click(self, event: Any, textbox: TextBox) -> None:
        menu = Menu()
        text = textbox.get_text()
        menu.add(text=app.lang("ctx_copy"), command=lambda e: textbox.copy())
        menu.add(text=app.lang("ctx_paste"), command=lambda e: textbox.paste())

        if text:
            menu.add(text=app.lang("ctx_clear"), command=lambda e: textbox.clear())

        if text != config.get_default("parameters"):
            menu.add(text=app.lang("cmd_reset"), command=lambda e: self.reset(textbox))

        items = files.get_list("parameters")[: args.max_list_items]

        if items:

            def cmd(s: str) -> None:
                config.set("parameters", s)
                textbox.set_text(s)
                textbox.focus_end()

            def forget(s: str) -> None:
                files.remove_parameters(s)
                self.on_right_click(event, textbox)

            utils.fill_recent(menu, items, text, cmd, alt_cmd=lambda s: forget(s))

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        config.reset_one("parameters")
        value = config.get_default("parameters")
        textbox.set_text(value)
        textbox.focus_end()

    def show_info(self) -> None:
        information = """Parameters for the models.

The format is TOML:

stream = true
presence_penalty = 1.5
stop = ["\\n\\n", "User:"]
logit_bias = {"50256" = -100, "11234" = 10}

[response_format]
type = "json_object"

Consult documentation or an AI on how and when to use this."""

        Dialog.show_msgbox(
            app.lang("title_information"), information
        )


parameters_prompt = ParametersPrompt()
