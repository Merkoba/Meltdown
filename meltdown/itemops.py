from __future__ import annotations

# Standard
from typing import TYPE_CHECKING, Any

# Modules
from .app import app
from .args import args
from .utils import utils
from .dialogs import Dialog, Commands
from .memory import memory
from .filecontrol import filecontrol


if TYPE_CHECKING:
    from .session import Item


class ItemOps:
    def action(
        self,
        mode: str,
        number: str,
        tab_id: str | None = None,
        history_mode: str = "normal",
        who: str = "both",
    ) -> None:
        from .models import models
        from .display import display
        from .output import Output

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        if not tabconvo.convo.items:
            tabconvo = display.get_last_tab_convo()

        if not tabconvo:
            return

        if not tabconvo.convo.items:
            return

        index = utils.get_index(number, tabconvo.convo.items)

        if index < 0:
            return

        if index >= len(tabconvo.convo.items):
            return

        item = tabconvo.convo.items[index]

        if not item:
            return

        user_text = item.user
        ai_text = item.ai
        files = item.files
        both_text = f"User: {user_text}\n\nAI: {ai_text}"
        no_history = history_mode == "no_history"
        history_cutoff = index if history_mode == "normal" else -1

        if mode == "repeat":
            if user_text:
                prompt = {
                    "text": user_text,
                    "files": files,
                    "no_history": no_history,
                    "history_cutoff": history_cutoff,
                }

                models.stream(prompt)
        elif mode == "copy":
            text = ""
            thoughts = utils.get_thoughts(ai_text)

            if args.strip_thoughts_copy:
                ai_text = utils.strip_thoughts(ai_text)

            if who:
                if who == "user":
                    text = user_text
                elif who == "ai":
                    text = ai_text
                elif who == "thoughts":
                    text = thoughts
                elif who == "both":
                    texts = []

                    if user_text:
                        text = ""

                        text += display.get_prompt(
                            "user", put_colons=False, data={"model": item.model}
                        )

                        text += f": {user_text}"

                        if files:
                            for file in files:
                                text += f"\n\nFile: {file}"

                        texts.append(text)

                    if ai_text:
                        text = ""

                        text += display.get_prompt(
                            "ai", put_colons=False, data={"model": item.model}
                        )

                        text += f": {ai_text}"
                        texts.append(text)

                    text = "\n\n".join(texts)

            if not text:
                return

            utils.copy(text, command=True)
        elif mode == "select":
            Output.select_item(index + 1)
        elif mode == "use":
            if who == "user":
                if user_text:
                    self.do_use_item(user_text)
            elif who == "ai":
                if ai_text:
                    self.do_use_item(ai_text)
            elif who == "both":
                if user_text and ai_text:
                    self.do_use_item(both_text)
        elif mode == "edit":
            text = ai_text if who == "ai" else user_text

            def on_ok(ans: dict[str, Any]) -> None:
                new_text = ans["text"]

                if who == "ai":
                    item.ai = new_text
                else:
                    item.user = new_text

                tabconvo.convo.update()
                display.reset_tab(tabconvo.tab)
                tabconvo.convo.print()
                Output.scroll_to_item(index + 1)

            Dialog.show_textbox(
                id_="edit_item",
                text=app.lang("menu_edit"),
                cmd_ok=on_ok,
                value=text,
            )
        elif mode == "info":
            self.do_show_info(item)

    def repeat(self, number: str, history_mode: str = "normal") -> None:
        if not number:
            number = "last"

        self.action("repeat", number, history_mode=history_mode)

    def copy(self, number: str) -> None:
        if not number:
            number = "last"

        self.action("copy", number)

    def select(self, number: str) -> None:
        if not number:
            number = "last"

        self.action("select", number)

    def use_item(self, number: str) -> None:
        if not number:
            number = "last"

        who = "ai"

        if args.use_both:
            who = "both"

        self.action("use", number, who=who)

    def do_use_item(self, text: str) -> None:
        from .formats import formats

        def action(mode: str) -> None:
            formats.do_open(mode, text=text)

        cmds = Commands()
        cmds.add(app.lang("cmd_file"), lambda a: self.make_file(text))
        cmds.add(app.lang("cmd_program"), lambda a: self.run_program(text))
        cmds.add(app.lang("cmd_markdown"), lambda a: action("markdown"))
        cmds.add(app.lang("cmd_text"), lambda a: action("text"))
        Dialog.show_dialog(app.lang("title_use_item"), cmds)

    def run_program(
        self, text: str | None = None, program: str | None = None, auto: bool = False
    ) -> None:
        if not text:
            last_item = self.last_item()

            if last_item:
                text = last_item.ai

        if not text:
            return

        def run() -> None:
            if program:
                memory.set_value("last_program", program)
                app.run_text_program(program, text)

        if program:
            run()
            return

        if auto and memory.last_program:
            program = memory.last_program
            run()
            return

        def action(ans: str) -> None:
            nonlocal program

            if not ans:
                return

            program = ans
            run()

        if args.use_program:
            action(args.use_program)
            return

        Dialog.show_input(
            app.lang("title_run_program"),
            lambda a: action(a),
            value=memory.last_program,
        )

    def show_info(self, number: str) -> None:
        if not number:
            number = "last"

        who = "ai"

        if args.use_both:
            who = "both"

        self.action("info", number, who=who)

    def do_show_info(self, item: Item) -> None:
        from .modelcontrol import modelcontrol

        parts = []

        if item.date:
            parts.append(
                f"{utils.to_date(item.date, minimal=args.minimal_info)} - {utils.time_ago(item.date, utils.now())}"
            )

        if item.model:
            model_name = modelcontrol.replace_llama_text(item.model)

            if modelcontrol.is_special(model_name):
                parts.append(utils.no_break(model_name))
            else:
                parts.append(utils.no_break(f"{app.lang('model')}: {model_name}"))

        if item.format:
            parts.append(f"{app.lang('format_noun')}: {item.format}")

        if item.duration:
            parts.append(f"{app.lang('duration')}: {item.duration:.2f} seconds")

        if item.user:
            w_user = len(utils.get_words(item.user))

            words = utils.singular_or_plural(
                w_user, app.lang("word"), app.lang("words")
            )

            parts.append(
                f"{app.lang('detail_user')}: {w_user} {words} ({len(item.user)} chars)"
            )

        if item.ai:
            thoughts, response = utils.split_thoughts(item.ai)
            w_ai = len(utils.get_words(response))
            words = utils.singular_or_plural(w_ai, app.lang("word"), app.lang("words"))
            ai_text = f"{app.lang('detail_ai')}: {w_ai} {words} ({len(response)} chars)"

            if len(thoughts) > 0:
                t_w_ai = len(utils.get_words(thoughts))

                t_words = utils.singular_or_plural(
                    t_w_ai, app.lang("word"), app.lang("words")
                )

                ai_text += f"\n{app.lang('thoughts')}: {t_w_ai} {t_words} ({len(thoughts)} chars)"

            parts.append(ai_text)

        if item.files:
            parts.extend(utils.no_break(f"File: {file}") for file in item.files)

        if item.seed is not None:
            parts.append(f"{app.lang('detail_seed')}: {item.seed}")

        if item.history is not None:
            parts.append(f"{app.lang('detail_history')}: {item.history}")

        if item.input_tokens:
            parts.append(f"{app.lang('input_tokens')}: {item.input_tokens}")

        if item.output_tokens:
            parts.append(f"{app.lang('output_tokens')}: {item.output_tokens}")

        if item.max_tokens is not None:
            parts.append(f"{app.lang('max_tokens')}: {item.max_tokens}")

        if item.temperature is not None:
            parts.append(f"{app.lang('temperature')}: {item.temperature}")

        if item.tokens_per_second:
            parts.append(f"TPS: {item.tokens_per_second}")

        if parts:
            text = "\n".join(parts)
            Dialog.show_msgbox(app.lang("title_information"), text)

    def last_item(self) -> Item | None:
        from .display import display

        tabconvo = display.get_tab_convo()

        if not tabconvo:
            return None

        if not tabconvo.convo.items:
            return None

        return tabconvo.convo.items[-1]

    def make_file(self, text: str) -> None:
        file = app.save_temp_file(text)
        filecontrol.edit_files()
        filecontrol.add_file(file)


itemops = ItemOps()
