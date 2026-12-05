from __future__ import annotations

# Standard
import re
import json
from pathlib import Path
from typing import Any

# Modules
from .app import app
from .dialogs import Dialog, Commands
from .display import display
from .args import args
from .session import session
from .session import Conversation
from .paths import paths
from .utils import utils
from .files import files
from .formats import formats
from .memory import memory
from .signals import signals
from .shared import shared


class Logs:
    def __init__(self) -> None:
        self.separator = "---"

    def menu(self) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_open"), lambda a: self.open_directory())
        cmds.add(app.lang("cmd_last"), lambda a: self.open_last_log())
        cmds.add(app.lang("cmd_save"), lambda a: self.save_menu())
        Dialog.show_dialog(app.lang("title_logs_menu"), commands=cmds)

    def save_menu(self, full: bool = True, tab_id: str | None = None) -> None:
        cmds = Commands()

        if full:
            cmds.add(app.lang("cmd_save_all"), lambda a: self.save_all())

        cmds.add(
            app.lang("cmd_markdown"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_markdown(tab_id=tab_id, thoughts=t)
            ),
        )

        cmds.add(
            app.lang("cmd_json"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_json(tab_id=tab_id, thoughts=t)
            ),
        )

        cmds.add(
            app.lang("cmd_text"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_text(tab_id=tab_id, thoughts=t)
            ),
        )

        Dialog.show_dialog(app.lang("save_conversation"), cmds)

    def save_all(self) -> None:
        cmds = Commands()

        cmds.add(
            app.lang("cmd_markdown"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_markdown(save_all=True, thoughts=t)
            ),
        )

        cmds.add(
            app.lang("cmd_json"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_json(save_all=True, thoughts=t)
            ),
        )

        cmds.add(
            app.lang("cmd_text"),
            lambda a: self.thoughts_menu(
                lambda t: self.to_text(save_all=True, thoughts=t)
            ),
        )

        Dialog.show_dialog(app.lang("save_all_conversations"), cmds)

    def safe_file_name(self, name: str) -> str:
        """Make a tab/conversation name usable as a file name inside the target dir."""
        if args.clean_names:
            name = utils.clean_name(name)

        # Names can come from AI-generated titles, never allow path separators
        name = re.sub(r"[/\\\x00]", "_", name)
        name = name[: shared.max_file_name_length].strip(" _.")

        if not name:
            name = utils.random_word()

        return name

    def get_save_path(
        self, base_dir: Path, name: str, ext: str, overwrite: bool
    ) -> Path:
        base_dir.mkdir(parents=True, exist_ok=True)
        file_name = f"{name}.{ext}"
        file_path = base_dir / file_name
        num = 2

        if (not overwrite) and args.increment_logs:
            while file_path.exists():
                file_name = f"{name}_{num}.{ext}"
                file_path = base_dir / file_name
                num += 1

                if num > 9999:
                    break

        return file_path

    def save_file(
        self,
        text: str,
        name: str,
        ext: str,
        save_all: bool,
        overwrite: bool,
        mode: str,
        silent: bool = False,
    ) -> str:
        text = text.strip()
        file_path = self.get_save_path(paths.logs, name, ext, overwrite)
        files.write(file_path, text)

        if not save_all:
            if (not silent) and (not args.quiet) and args.log_feedback:
                utils.saved_path(file_path)

            cmd = ""
            signal = ""

            if args.open_on_log:
                app.open_generic(str(file_path))

            if (mode == "text") and args.on_log_text:
                cmd = args.on_log_text
            elif (mode == "json") and args.on_log_json:
                cmd = args.on_log_json
            elif (mode == "markdown") and args.on_log_markdown:
                cmd = args.on_log_markdown
            elif args.on_log:
                cmd = args.on_log

            if cmd:
                app.run_program(cmd, str(file_path))
            elif args.open_log:
                app.open_generic(str(file_path))

            if (mode == "text") and args.log_signal_text:
                signal = args.log_signal_text
            elif (mode == "json") and args.log_signal_json:
                signal = args.log_signal_json
            elif (mode == "markdown") and args.log_signal_markdown:
                signal = args.log_signal_markdown
            elif args.log_signal:
                signal = args.log_signal

            if signal:
                signals.run(signal)

        return str(file_path)

    def save(
        self,
        mode: str,
        save_all: bool,
        name: str | None = None,
        tab_id: str | None = None,
        include_thoughts: bool = False,
        silent: bool = False,
    ) -> list[str]:
        num = 0
        last_log = ""
        ext = formats.get_ext(mode)
        overwrite = bool(name)
        saved_paths: list[str] = []

        def save(content: str, name_: str) -> None:
            nonlocal num, last_log

            if not content:
                return

            num += 1

            name_ = self.safe_file_name(name_)

            last_log = self.save_file(
                content,
                name_,
                ext,
                save_all,
                overwrite=overwrite,
                mode=mode,
                silent=silent,
            )

            saved_paths.append(last_log)

        if save_all:
            conversations = [
                session.get_conversation(key) for key in session.conversations
            ]
        else:
            tabconvo = display.get_tab_convo(tab_id)

            if not tabconvo:
                return saved_paths

            conversations = [tabconvo.convo]

        if (len(conversations) > 1) and args.concat_logs:
            contents = []

            for conversation in conversations:
                if not conversation:
                    continue

                if not conversation.items:
                    continue

                contents.append(self.get_content(mode, conversation, include_thoughts))

            if mode == "text":
                content = f"\n\n{self.separator}\n\n".join(contents)
            elif mode == "json":
                json_list = []

                for c in contents:
                    if c:
                        try:
                            data = json.loads(c)

                            if isinstance(data, list):
                                json_list.extend(data)
                            else:
                                json_list.append(data)
                        except Exception:
                            pass

                content = json.dumps(json_list, indent=4)
            elif mode == "markdown":
                content = f"\n\n{self.separator}\n\n".join(contents)
            else:
                content = ""

            name_ = f"{len(contents)}_{utils.random_word()}"
            save(content, name_)
        else:
            for conversation in conversations:
                if not conversation:
                    continue

                if not conversation.items:
                    continue

                content = self.get_content(mode, conversation, include_thoughts)
                name_ = name or conversation.name
                save(content, name_)

        if save_all:
            if silent or args.quiet or (not args.log_feedback):
                return saved_paths

            f_type = formats.get_name(mode)

            word = utils.singular_or_plural(
                num, app.lang("log_single"), app.lang("log_plural")
            )

            msg = f"{num} {f_type} {word} saved."
            display.print(utils.emoji_text(msg, "storage"))

        if last_log:
            memory.set_value("last_log", last_log)

        return saved_paths

    def to_text(
        self,
        save_all: bool = False,
        name: str | None = None,
        tab_id: str | None = None,
        thoughts: str = "auto",
        silent: bool = False,
    ) -> list[str]:
        include_thoughts = self.include_thoughts(thoughts)

        return self.save(
            "text",
            save_all,
            name,
            tab_id=tab_id,
            include_thoughts=include_thoughts,
            silent=silent,
        )

    def to_json(
        self,
        save_all: bool = False,
        name: str | None = None,
        tab_id: str | None = None,
        thoughts: str = "auto",
        silent: bool = False,
    ) -> list[str]:
        include_thoughts = self.include_thoughts(thoughts)

        return self.save(
            "json",
            save_all,
            name,
            tab_id=tab_id,
            include_thoughts=include_thoughts,
            silent=silent,
        )

    def to_markdown(
        self,
        save_all: bool = False,
        name: str | None = None,
        tab_id: str | None = None,
        thoughts: str = "auto",
        silent: bool = False,
    ) -> list[str]:
        include_thoughts = self.include_thoughts(thoughts)

        return self.save(
            "markdown",
            save_all,
            name,
            tab_id=tab_id,
            include_thoughts=include_thoughts,
            silent=silent,
        )

    def get_text(
        self, conversation: Conversation, include_thoughts: bool = False
    ) -> str:
        if not conversation:
            return ""

        if not conversation.items:
            return ""

        text = formats.get_text(conversation, include_thoughts=include_thoughts)

        if not text:
            return ""

        return self.text_details(text, conversation)

    def text_details(
        self,
        text: str,
        conversation: Conversation,
        minimal: bool = False,
        include_title: bool = True,
    ) -> str:
        full_text = ""

        if not minimal:
            if include_title:
                full_text += f"{app.lang('name')}: {conversation.name}\n"

        models = formats.get_models(conversation)
        multi_models = len(models) > 1
        header_labels: list[str] | None = None

        if not minimal:
            last_date = conversation.items[-1].date if conversation.items else None
            date_value = last_date if last_date else utils.now()
            date_saved = utils.to_date(date_value)
            full_text += f"{app.lang('info_date')}: {date_saved}\n"

        if models:
            model_lines: list[str] = []

            if multi_models and args.log_references:
                header_labels, _ = formats.build_model_refs(conversation)
                model_lines.extend(f"{app.lang('model')}: {h}" for h in header_labels)
            else:
                model_lines.extend(f"{app.lang('model')}: {m}" for m in models)

            full_text += "\n".join(model_lines)

        full_text += f"\n\n{self.separator}\n\n"
        full_text += text
        return full_text

    def get_json(
        self, conversation: Conversation, include_thoughts: bool = False
    ) -> str:
        if not conversation:
            return ""

        if not conversation.items:
            return ""

        return formats.get_json(conversation, include_thoughts=include_thoughts)

    def get_markdown(
        self,
        conversation: Conversation,
        include_thoughts: bool = False,
        include_prompts: bool = True,
        include_details: bool = True,
    ) -> str:
        if not conversation:
            return ""

        if not conversation.items:
            return ""

        text = formats.get_markdown(
            conversation,
            include_thoughts=include_thoughts,
            include_prompts=include_prompts,
        )

        if not text:
            return ""

        if include_details:
            return self.markdown_details(text, conversation)

        return text

    def markdown_details(
        self,
        text: str,
        conversation: Conversation,
        minimal: bool = False,
        include_title: bool = True,
    ) -> str:
        full_text = ""

        if not minimal:
            if include_title:
                full_text += f"# {conversation.name}\n\n"

        models = formats.get_models(conversation)
        multi_models = len(models) > 1
        header_labels: list[str] | None = None

        if not minimal:
            last_date = conversation.items[-1].date if conversation.items else None
            date_value = last_date if last_date else utils.now()
            date_saved = utils.to_date(date_value)
            full_text += f"**{app.lang('info_date')}:** {date_saved}\n\n"

        if models:
            model_lines: list[str] = []

            if multi_models and args.log_references:
                header_labels, _ = formats.build_model_refs(conversation)

                model_lines.extend(
                    f"**{app.lang('model')}:** {h}" for h in header_labels
                )
            else:
                model_lines.extend(f"**{app.lang('model')}:** {m}" for m in models)

            full_text += "\n\n".join(model_lines)

        full_text += f"\n\n{self.separator}\n\n"
        full_text += text
        return full_text

    def open_last_log(self) -> None:
        if not memory.last_log:
            return

        app.open_generic(memory.last_log)

    def get_content(
        self, mode: str, conversation: Conversation, include_thoughts: bool = False
    ) -> str:
        if mode == "text":
            text = self.get_text(conversation, include_thoughts)
        elif mode == "json":
            text = self.get_json(conversation, include_thoughts)
        elif mode == "markdown":
            text = self.get_markdown(conversation, include_thoughts)
        else:
            text = ""

        return text.strip()

    def open_directory(self) -> None:
        paths.logs.mkdir(parents=True, exist_ok=True)
        app.open_generic(str(paths.logs))

    def include_thoughts(self, thoughts: str) -> bool:
        include_thoughts = not args.strip_thoughts_logs

        if thoughts == "toggle":
            include_thoughts = not include_thoughts
        elif thoughts == "off":
            include_thoughts = False
        elif thoughts == "on":
            include_thoughts = True

        return include_thoughts

    def thoughts_menu(self, callback: Any) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_yes"), lambda a: callback("on"))
        cmds.add(app.lang("cmd_no"), lambda a: callback("off"))
        cmds.add(app.lang("cmd_auto"), lambda a: callback("auto"))
        Dialog.show_dialog(app.lang("include_thoughts"), cmds)

    def make_pdf(self, tab_id: str | None = None, name: str | None = None) -> None:
        import markdown
        import weasyprint

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        if not tabconvo.convo.items:
            return

        text = self.get_markdown(
            tabconvo.convo,
            include_prompts=args.pdf_prompts,
            include_thoughts=args.pdf_thoughts,
            include_details=args.pdf_details,
        )

        if not text:
            return

        html = markdown.markdown(text, extensions=["fenced_code", "tables"])

        if name == "last" and memory.last_pdf:
            out_path = Path(paths.documents, memory.last_pdf)
        else:
            overwrite = bool(name) and (name != "last")

            if not name or (name == "last"):
                name = tabconvo.convo.name

            name = self.safe_file_name(name)
            out_path = self.get_save_path(paths.documents, name, "pdf", overwrite)

        memory.set_value("last_pdf", out_path.name)
        weasyprint.HTML(string=html).write_pdf(str(out_path))

        if not args.quiet and args.pdf_feedback:
            utils.saved_path(out_path)

        if args.pdf_open:
            app.open_generic(str(out_path))


logs = Logs()
