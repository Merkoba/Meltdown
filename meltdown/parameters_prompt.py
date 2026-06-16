from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .config import config
from .menus import Menu
from .dialogs import Dialog, Commands
from .textbox import TextBox


class ParametersPrompt:
    def write(self, maxed: bool = False) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_info())

        Dialog.show_textbox(
            "parameters",
            app.lang("title_parameters"),
            lambda a: self.action(a),
            value=config.get_auto("parameters"),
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

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        config.set("parameters", "auto")
        value = config.get_default("parameters")
        textbox.set_text(value)
        textbox.focus_end()

    def show_info(self) -> None:
        Dialog.show_msgbox(
            app.lang("title_information"), app.lang("parameters_information")
        )


parameters_prompt = ParametersPrompt()
