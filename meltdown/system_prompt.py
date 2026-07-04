from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .args import args
from .config import config
from .utils import utils
from .menus import Menu
from .dialogs import Dialog, Commands
from .files import files
from .textbox import TextBox
from .fragments import fragments


class SystemPrompt:
    def write(self, text: str | None = None, maxed: bool = False) -> None:
        if text:
            config.set("system", text)
            return

        cmds = Commands()
        cmds.add(app.lang("cmd_show"), lambda a: self.show_system())

        Dialog.show_textbox(
            "system",
            app.lang("title_system_prompt"),
            lambda a: self.action(a),
            value=config.get_auto("system"),
            start_maximized=maxed,
            on_right_click=self.on_right_click,
            commands=cmds,
        )

    def action(self, ans: dict[str, Any]) -> None:
        config.set("system", ans["text"].strip())

    def on_right_click(self, event: Any, textbox: TextBox) -> None:
        menu = Menu()
        text = textbox.get_text()
        menu.add(text=app.lang("ctx_copy"), command=lambda e: textbox.copy())
        menu.add(text=app.lang("ctx_paste"), command=lambda e: textbox.paste())

        if text:
            menu.add(text=app.lang("ctx_clear"), command=lambda e: textbox.clear())

        if text != config.get_default("system"):
            menu.add(text=app.lang("ctx_reset"), command=lambda e: self.reset(textbox))

        items = files.get_list("systems")[: args.max_list_items]

        if items:

            def cmd(s: str) -> None:
                config.set("system", s)
                textbox.set_text(s)
                textbox.focus_end()

            def forget(s: str) -> None:
                files.remove_system(s)
                self.on_right_click(event, textbox)

            utils.fill_recent(menu, items, text, cmd, alt_cmd=lambda s: forget(s))

        menu.show(event)

    def reset(self, textbox: TextBox) -> None:
        config.set("system", "auto")
        value = config.get_default("system")
        textbox.set_text(value)
        textbox.focus_end()

    def show_system(self) -> None:
        text = self.frag_system()
        text = utils.replace_keywords(text)
        Dialog.show_msgbox(app.lang("title_system_prompt"), text)

    def get_system(self, text: str, system: str | None = None) -> str:
        frags = fragments.get_fragments(text)
        items = [self.frag_system(system), *frags]
        return "\n\n".join(utils.replace_keywords(x) for x in items)

    def frag_system(self, system: str | None = None) -> str:
        if system is None:
            system = config.get_auto("system")

        system = system.strip()
        return fragments.replace(str(system))


system_prompt = SystemPrompt()
