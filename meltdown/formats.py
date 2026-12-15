from __future__ import annotations

# Standard
import re
import json
import tempfile
from pathlib import Path
from typing import Any

# Modules
from .app import app
from .args import args
from .utils import utils
from .config import config
from .session import Conversation
from .display import display
from .files import files
from .dialogs import Dialog, Commands
from .output import Output


class Formats:
    def get_items(self, conversation: Conversation, mode: str) -> list[Any]:
        if mode == "first":
            return conversation.items[:1]

        if mode == "last":
            return conversation.items[-1:]

        return conversation.items

    def get_models(self, conversation: Conversation) -> list[str]:
        models: list[str] = []
        seen: set[str] = set()

        if not conversation or not getattr(conversation, "items", None):
            return models

        for it in conversation.items:
            m = getattr(it, "model", None)

            if m:
                m_name = utils.model_name(m)

                if m_name not in seen:
                    models.append(m_name)
                    seen.add(m_name)

        return models

    def build_model_refs(
        self, conversation: Conversation
    ) -> tuple[list[str], dict[str, int]]:
        models = self.get_models(conversation)
        ref_map: dict[str, int] = {m: i + 1 for i, m in enumerate(models)}
        header_labels = [f"{m} ({ref_map[m]})" for m in models]

        return header_labels, ref_map

    def get_names(self, mode: str) -> tuple[str, str]:
        name_user = ""
        name_ai = ""

        if mode in ("log", "view"):
            if args.log_name_user:
                name_user = args.log_name_user

            if args.log_name_ai:
                name_ai = args.log_name_ai
        elif mode == "upload":
            if args.upload_name_user:
                name_user = args.upload_name_user

            if args.upload_name_ai:
                name_ai = args.upload_name_ai

        if not name_user:
            if config.name_user:
                name_user = config.name_user

        if not name_ai:
            if config.name_ai:
                name_ai = config.name_ai

        return name_user, name_ai

    def get_avatars(self, mode: str) -> bool:
        if mode in ("log", "view"):
            return args.avatars_logs

        if mode == "upload":
            return args.avatars_uploads

        return True

    def get_separate(self, mode: str) -> bool:
        if mode in ("log", "view"):
            return args.separate_logs

        if mode == "upload":
            return args.separate_uploads

        return True

    def get_files(self, mode: str) -> bool:
        if mode in ("log", "view"):
            return args.files_logs

        if mode == "upload":
            return args.files_uploads

        return True

    def get_generic(self, mode: str) -> bool:
        if mode in ("log", "view"):
            return args.generic_names_logs

        if mode == "upload":
            return args.generic_names_uploads

        return False

    def get_extra_info(self, name_mode: str) -> bool:
        if name_mode in ("log", "view"):
            return args.extra_info_logs

        if name_mode == "upload":
            return args.extra_info_uploads

        return False

    def get_json(
        self,
        conversation: Conversation,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
        generic: bool | None = None,
    ) -> str:
        ensure_ascii = args.ascii_logs

        return self.to_json(
            conversation,
            ensure_ascii=ensure_ascii,
            mode=mode,
            name_mode=name_mode,
            include_thoughts=include_thoughts,
            include_prompts=include_prompts,
            generic=generic,
        )

    def to_json(
        self,
        conversation: Conversation,
        ensure_ascii: bool = True,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
        generic: bool | None = None,
    ) -> str:
        obj = conversation.to_dict()
        items = self.get_items(conversation, mode)
        obj["items"] = [item.to_dict() for item in items]
        header_labels, ref_map = self.build_model_refs(conversation)
        use_refs = False
        include_files = self.get_files(name_mode)

        if args.log_references and len(header_labels) > 1:
            use_refs = True

        if use_refs:
            obj["models"] = header_labels

        for o in obj["items"]:
            o["ai"] = self.check_content(o["ai"], name_mode, include_thoughts)

            if use_refs:
                model = o.get("model")

                if model:
                    model = utils.model_name(model)

                if model in ref_map:
                    o["model_ref"] = ref_map[model]

            if not include_prompts:
                o.pop("user", None)

            # Text and markdown already leave file paths out when files are
            # disabled for logs or uploads, JSON has to honor that as well.
            if not include_files:
                o.pop("files", None)

        name_user, name_ai = self.get_names(name_mode)

        if generic is None:
            generic = self.get_generic(name_mode)

        if generic:
            name_user = "User"
            name_ai = "AI"

        if config.name_user and include_prompts:
            obj["name_user"] = name_user

        if config.name_ai:
            obj["name_ai"] = name_ai

        if config.avatar_user and include_prompts:
            obj["avatar_user"] = config.avatar_user

        if config.avatar_ai:
            obj["avatar_ai"] = config.avatar_ai

        return json.dumps(obj, indent=4, ensure_ascii=ensure_ascii)

    def get_text(
        self,
        conversation: Conversation,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
        generic: bool | None = None,
    ) -> str:
        if mode == "minimal":
            avatars = False
            separate = False
            files = False

            if generic is None:
                generic = True
        else:
            avatars = self.get_avatars(name_mode)
            separate = self.get_separate(name_mode)
            files = self.get_files(name_mode)

            if generic is None:
                generic = self.get_generic(name_mode)

        return self.to_text(
            conversation,
            avatars=avatars,
            generic=generic,
            separate=separate,
            files=files,
            mode=mode,
            name_mode=name_mode,
            include_thoughts=include_thoughts,
            include_prompts=include_prompts,
        )

    def to_text(
        self,
        conversation: Conversation,
        avatars: bool = True,
        generic: bool = False,
        separate: bool = False,
        files: bool = True,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
    ) -> str:
        log = ""
        name_user, base_name_ai = self.get_names(name_mode)
        items = self.get_items(conversation, mode)
        extra_info = self.get_extra_info(name_mode)
        header_labels, ref_map = self.build_model_refs(conversation)
        use_refs = False

        if args.log_references and len(header_labels) > 1:
            use_refs = True

        for i, item in enumerate(items):
            for key in ["user", "ai"]:
                if key == "user" and (not include_prompts):
                    continue

                current_name_ai = base_name_ai

                if use_refs and key == "ai":
                    model = getattr(item, "model", None)

                    if model:
                        model = utils.model_name(model)

                    if model in ref_map:
                        ref_num = ref_map[model]

                        if not include_prompts:
                            current_name_ai = f"{model} ({ref_num})"
                        elif current_name_ai:
                            current_name_ai = f"{current_name_ai} ({ref_num})"
                        else:
                            current_name_ai = f"AI ({ref_num})"

                if include_prompts or (use_refs and key == "ai"):
                    prompt = display.get_prompt(
                        key,
                        show_avatar=avatars,
                        generic=generic,
                        name_user=name_user,
                        name_ai=current_name_ai,
                    )

                    marker = Output.get_marker(key)

                    if prompt.startswith(marker):
                        prompt = prompt[len(marker) :]

                    if extra_info and (key == "ai"):
                        prompt += f" ({getattr(item, 'model', '')})\n\n"

                    log += prompt

                content = getattr(item, key)

                if key == "ai":
                    content = self.check_content(content, name_mode, include_thoughts)

                log += content + "\n\n"

                if files and key == "user":
                    if item.files:
                        for f in item.files:
                            log += f"File: {f}\n"

                        log += "\n"

            if (i < (len(items) - 1)) and separate:
                log += "---\n\n"

        return log.strip()

    def get_markdown(
        self,
        conversation: Conversation,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
        generic: bool | None = None,
    ) -> str:
        avatars = self.get_avatars(name_mode)
        separate = self.get_separate(name_mode)
        files = self.get_files(name_mode)

        if generic is None:
            generic = self.get_generic(name_mode)

        return self.to_markdown(
            conversation,
            avatars=avatars,
            generic=generic,
            separate=separate,
            files=files,
            mode=mode,
            name_mode=name_mode,
            include_thoughts=include_thoughts,
            include_prompts=include_prompts,
        )

    def to_markdown(
        self,
        conversation: Conversation,
        avatars: bool = True,
        generic: bool = False,
        separate: bool = False,
        files: bool = True,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
    ) -> str:
        log = ""
        items = self.get_items(conversation, mode)
        name_user, base_name_ai = self.get_names(name_mode)
        extra_info = self.get_extra_info(name_mode)
        header_labels, ref_map = self.build_model_refs(conversation)
        use_refs = False

        if args.log_references and len(header_labels) > 1:
            use_refs = True

        if args.emojis:
            thinking = f"🧠 {app.lang('msg_thinking')}"
        else:
            thinking = f"{app.lang('msg_thinking')}"

        for i, item in enumerate(items):
            for key in ["user", "ai"]:
                if key == "user" and (not include_prompts):
                    continue

                current_name_ai = base_name_ai

                if use_refs and key == "ai":
                    model = getattr(item, "model", None)

                    if model:
                        model = utils.model_name(model)

                    if model in ref_map:
                        ref_num = ref_map[model]

                        if not include_prompts:
                            current_name_ai = f"{model} ({ref_num})"
                        elif current_name_ai:
                            current_name_ai = f"{current_name_ai} ({ref_num})"
                        else:
                            current_name_ai = f"AI ({ref_num})"

                if include_prompts or (use_refs and key == "ai"):
                    prompt = display.get_prompt(
                        key,
                        show_avatar=avatars,
                        generic=generic,
                        name_user=name_user,
                        name_ai=current_name_ai,
                    )

                    if extra_info and (key == "ai"):
                        prompt += f" ({getattr(item, 'model', '')})\n\n"

                    log += prompt

                value = getattr(item, key).strip()

                if key == "ai":
                    value = self.check_content(value, name_mode, include_thoughts)

                    if name_mode == "upload":
                        thoughts = utils.slug(app.lang("thoughts"))
                        marker = "\u200b\u200b\u200b"

                        def thought_replacer(
                            match: re.Match[str],
                            thoughts: str = thoughts,
                            marker: str = marker,
                        ) -> str:
                            content = match.group(1)
                            # Inject a zero-width space to break downstream div parsing
                            # while rendering perfectly normal in the UI.
                            content = content.replace("<think>", "<\u200bthink>")
                            content = content.replace("</think>", "<\u200b/think>")
                            return f"```{thoughts}{marker}\n{content}\n```"

                        value = re.sub(
                            r"(?m)^[ \t]*<think>[ \t]*\n(.*?)\n[ \t]*</think>[ \t]*$",
                            thought_replacer,
                            value,
                            flags=re.DOTALL,
                        )
                    else:
                        value = value.replace("<think>", f"{thinking}\n")
                        value = value.replace("</think>", "\n---")
                elif key == "user":
                    value = value.replace("<think>", "<\u200bthink>")
                    value = value.replace("</think>", "<\u200b/think>")

                if re.match(r"^#{1,6}\s", value) and (not log.endswith("\n")):
                    log += "\n\n"

                if value.startswith("```") and (not extra_info):
                    log += "\n\n"

                log += f"{value}\n\n"

                if files and key == "user":
                    if item.files:
                        for f in item.files:
                            log += f"**File:** {f}\n"

                        log += "\n"

            if i < len(items) - 1 and separate:
                log += "---\n\n"

        return log.strip()

    def get_raw(
        self,
        conversation: Conversation,
        mode: str = "all",
        name_mode: str = "normal",
        include_thoughts: bool = False,
        include_prompts: bool = True,
        generic: bool | None = None,
    ) -> str:
        items = self.get_items(conversation, mode)
        text = ""

        for item in items:
            if item.user and include_prompts:
                text += f"{item.user}\n\n"

            ai_content = item.ai
            ai_content = self.check_content(ai_content, name_mode, include_thoughts)
            text += f"{ai_content}\n\n"

        return text.strip()

    def do_open(
        self, mode: str, cmd: str | None = None, text: str | None = None
    ) -> None:
        if not cmd:
            if mode == "text":
                cmd = args.program_text or args.program
            elif mode == "json":
                cmd = args.program_json or args.program
            elif mode == "markdown":
                cmd = args.program_markdown or args.program

        tabconvo = display.get_tab_convo()

        if not tabconvo:
            return

        if not tabconvo.convo.items:
            return

        if not text:
            if mode == "text":
                text = self.get_text(tabconvo.convo)
            elif mode == "json":
                text = self.get_json(tabconvo.convo)
            elif mode == "markdown":
                text = self.get_markdown(tabconvo.convo)
            else:
                return

        ext = self.get_ext(mode)
        tmpdir = tempfile.gettempdir()
        name = f"mlt_{utils.now_int()}.{ext}"
        path = Path(tmpdir, name)
        files.write_private(path, text, nofollow=True)
        app.open_generic(str(path), opener=cmd)

    def do_view(self, mode: str) -> None:
        if mode == "text":
            self.view_text()
        elif mode == "json":
            self.view_json()
        elif mode == "markdown":
            self.view_markdown()

    def view_text(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        thoughts = not args.strip_thoughts_views

        text = self.get_text(
            tabconvo.convo, name_mode="view", include_thoughts=thoughts
        )

        name = display.get_tab_name(tabconvo.tab.tab_id)

        if text:
            new_tab = display.make_tab(name=f"{name} Text", mode="ignore")

            if not new_tab:
                return

            display.print(text, tab_id=new_tab)
            display.to_top(tab_id=new_tab)

    def view_json(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        thoughts = not args.strip_thoughts_views

        text = self.get_json(
            tabconvo.convo, name_mode="view", include_thoughts=thoughts
        )

        name = display.get_tab_name(tabconvo.tab.tab_id)

        if text:
            new_tab = display.make_tab(name=f"{name} JSON", mode="ignore")

            if not new_tab:
                return

            display.print(text, tab_id=new_tab)
            display.to_top(tab_id=new_tab)

    def view_markdown(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        thoughts = not args.strip_thoughts_views

        text = self.get_markdown(
            tabconvo.convo, name_mode="view", include_thoughts=thoughts
        )

        name = display.get_tab_name(tabconvo.tab.tab_id)

        if text:
            new_tab = display.make_tab(name=f"{name} Markdown", mode="ignore")

            if not new_tab:
                return

            display.print(text, tab_id=new_tab)
            display.format_text(tab_id=new_tab, mode="view", force=True)
            display.to_top(tab_id=new_tab)

    def do_copy(self, mode: str) -> None:
        if mode == "text":
            self.copy_text()
        elif mode == "json":
            self.copy_json()
        elif mode == "markdown":
            self.copy_markdown()

    def copy_text(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        text = self.get_text(tabconvo.convo)

        if not text:
            return

        utils.copy(text)

    def copy_json(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        text = self.get_json(tabconvo.convo)

        if not text:
            return

        utils.copy(text)

    def copy_markdown(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        text = self.get_markdown(tabconvo.convo)

        if not text:
            return

        utils.copy(text)

    def do_use(self, mode: str) -> None:
        from .upload import upload

        cmds = Commands()
        cmds.add(app.lang("cmd_open"), lambda a: self.do_open(mode))
        cmds.add(app.lang("cmd_view"), lambda a: self.do_view(mode))
        cmds.add(app.lang("cmd_copy"), lambda a: self.do_copy(mode))
        cmds.add(app.lang("cmd_upload"), lambda a: upload.upload(format_=mode))
        name = self.get_name(mode, True)
        Dialog.show_dialog(f"{app.lang('to_use')} {name}", cmds)

    def get_name(self, mode: str, capitalize: bool = False) -> str:
        name = ""

        if mode == "text":
            name = "text"
        elif mode == "json":
            name = "JSON"
        elif mode == "markdown":
            name = "markdown"

        if capitalize:
            if name != "JSON":
                name = name.capitalize()

        return name

    def get_ext(self, mode: str) -> str:
        ext = ""

        if mode == "text":
            ext = "txt"
        elif mode == "json":
            ext = "json"
        elif mode == "markdown":
            ext = "md"

        return ext

    def to_tempfile(self, tab_id: str | None = None, mode: str = "raw") -> Path | None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return None

        if not tabconvo.convo.items:
            return None

        if mode == "text":
            text = self.get_text(tabconvo.convo)
            ext = "txt"
        elif mode == "json":
            text = self.get_json(tabconvo.convo)
            ext = "json"
        elif mode == "markdown":
            text = self.get_markdown(tabconvo.convo)
            ext = "md"
        elif mode == "raw":
            text = self.get_raw(tabconvo.convo)
            ext = "txt"
        else:
            return None

        tmpdir = tempfile.gettempdir()
        name = f"mlt_conv_{utils.now_int()}.{ext}"
        path = Path(tmpdir, name)
        files.write_private(path, text, nofollow=True)
        return path

    def check_content(
        self, content: str, name_mode: str, include_thoughts: bool
    ) -> str:
        if not include_thoughts:
            content = utils.strip_thoughts(content)

        return content

    def view_markdown_text(self, text: str) -> None:
        new_tab = display.make_tab(name="Markdown", mode="ignore")

        if not new_tab:
            return

        display.print(text, tab_id=new_tab)
        display.format_text(tab_id=new_tab, mode="all", force=True)
        display.to_top(tab_id=new_tab)


formats = Formats()
