from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .args import args
from .utils import utils
from .display import display
from .harambe import Harambe
from .rentry import Rentry
from .melt import Melt
from .dialogs import Dialog, Commands
from .formats import formats
from .logs import logs


class Upload:
    service: str = "harambe"
    full: bool = False

    def service_picker(
        self,
        tab_id: str | None = None,
        mode: str = "",
        full: bool = False,
        service: str = "",
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages()
        ignored = display.is_ignored()

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        self.full = full
        self.service = service

        def action(srv: str) -> None:
            self.service = srv
            self.upload_picker(tab_id=tab_id, mode=mode)

        if self.service:
            action(self.service)
            return

        if not self.full:
            if args.upload_service == "harambe":
                action("harambe")
                return

            if args.upload_service == "rentry":
                action("rentry")
                return

            if args.upload_service == "melt":
                action("melt")
                return

        cmds = Commands()
        cmds.add("Harambe", lambda a: action("harambe"))
        cmds.add("Rentry", lambda a: action("rentry"))
        cmds.add("Melt", lambda a: action("melt"))
        Dialog.show_dialog(app.lang("title_upload_service"), commands=cmds)

    def upload_picker(self, tab_id: str | None = None, mode: str = "") -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages()
        ignored = display.is_ignored()

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def action(fmt: str) -> None:
            self.title_picker(tab_id=tab_id, mode=mode, fmt=fmt)

        if mode:
            action(mode)
            return

        if not self.full:
            if args.upload_format == "text":
                action("text")
                return

            if args.upload_format == "json":
                action("json")
                return

            if args.upload_format == "markdown":
                action("markdown")
                return

            if args.upload_format == "raw":
                action("raw")
                return

        if text:
            action("text")
        else:
            cmds = Commands()
            cmds.add(app.lang("cmd_raw"), lambda a: action("raw"))
            cmds.add(app.lang("cmd_json"), lambda a: action("json"))
            cmds.add(app.lang("cmd_text"), lambda a: action("text"))
            cmds.add(app.lang("cmd_markdown"), lambda a: action("markdown"))
            Dialog.show_dialog(app.lang("upload_format"), commands=cmds)

    def title_picker(
        self, tab_id: str | None = None, mode: str = "", fmt: str = ""
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages()
        ignored = display.is_ignored()

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def action(title: str) -> None:
            self.upload(tab_id=tab_id, mode=mode, format_=fmt, title=title)

        if self.service not in ["harambe", "melt"]:
            action("")
            return

        if args.upload_title:
            action(args.upload_title)
            return

        tab = display.get_tab(tab_id)

        if tab:
            value = tab.page.name
        else:
            value = ""

        Dialog.show_input(
            app.lang("title"),
            lambda text: action(text),
            value=value,
        )

    def privacy_picker(
        self,
        tab_id: str | None = None,
        mode: str = "",
        format_: str = "text",
        title: str = "",
        include_prompts: bool | None = None,
        include_thoughts: bool | None = None,
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages()
        ignored = display.is_ignored()

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def action(is_public: bool) -> None:
            self.do_upload(
                tab_id=tab_id,
                mode=mode,
                format_=format_,
                public=is_public,
                title=title,
                include_prompts=include_prompts,
                include_thoughts=include_thoughts,
            )

        if not self.full:
            if args.upload_privacy == "public":
                action(True)
                return

            if args.upload_privacy == "private":
                action(False)
                return

        cmds = Commands()
        cmds.add(app.lang("public"), lambda a: action(True))
        cmds.add(app.lang("private"), lambda a: action(False))
        Dialog.show_dialog(app.lang("upload_privacy"), commands=cmds)

    def upload(
        self,
        tab_id: str | None = None,
        mode: str = "",
        format_: str = "markdown",
        title: str = "",
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages()
        ignored = display.is_ignored()

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def procedure(
            m: str,
            fmt: str = "",
            include_prompts: bool | None = None,
            include_thoughts: bool | None = None,
        ) -> None:
            fmt = fmt or format_

            if self.service == "harambe":
                self.privacy_picker(
                    tab_id=tab_id,
                    mode=m,
                    format_=fmt,
                    title=title,
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )
            else:
                self.do_upload(
                    tab_id=tab_id,
                    mode=m,
                    format_=fmt,
                    title=title,
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )

        if mode in ["first", "last", "all"]:
            procedure(mode)
            return

        def action(m: str, ans: dict[str, Any]) -> None:
            Dialog.hide_all()
            toggles = ans.get("toggles", {})
            include_prompts = toggles.get(app.lang("prompts"))
            include_thoughts = toggles.get(app.lang("thoughts"))

            procedure(
                m, include_prompts=include_prompts, include_thoughts=include_thoughts
            )

        if text:
            procedure("text")
            return

        cmds = Commands()
        cmds.add(app.lang("upload_first"), lambda a: action("first", a))
        cmds.add(app.lang("upload_last"), lambda a: action("last", a))
        cmds.add(app.lang("upload_all"), lambda a: action("all", a))
        text = app.lang("upload_parts")

        toggles: dict[str, Any] = {
            app.lang("prompts"): (
                args.upload_prompts,
                app.lang("tip_upload_prompts"),
            ),
            app.lang("thoughts"): (
                args.upload_thoughts,
                app.lang("tip_upload_thoughts"),
            ),
        }

        Dialog.show_dialog(
            text,
            commands=cmds,
            toggles=toggles,
        )

    def after_upload(self, url: str, password: str, tab_id: str) -> None:
        if password:
            m = f"{url} ({password})"
        else:
            m = url

        display.print(
            f"🌐 {app.lang('uploaded')}: {m}",
            do_format=True,
            tab_id=tab_id,
        )

        def open_url() -> None:
            app.open_url(url)

        def copy_url() -> None:
            utils.copy(url)

        def copy_all() -> None:
            utils.copy(f"{url} ({password})")

        cmds = Commands()

        if password:
            cmds.add(app.lang("cmd_copy_all"), lambda a: copy_all())

        cmds.add(app.lang("cmd_copy_url"), lambda a: copy_url())
        cmds.add(app.lang("cmd_open"), lambda a: open_url())

        if password:
            msg = f"{app.lang('uploaded')} ({password})"
        else:
            msg = app.lang("uploaded")

        Dialog.show_dialog(msg, commands=cmds)

    def do_upload(
        self,
        tab_id: str | None = None,
        mode: str = "all",
        format_: str = "markdown",
        public: bool = False,
        title: str = "",
        include_prompts: bool | None = None,
        include_thoughts: bool | None = None,
    ) -> None:
        if not tab_id:
            tab_id = display.current_tab

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        text = display.get_selected_text(tab_id)

        if not text:
            if not tabconvo.convo.items:
                raw_text = display.get_raw_text(tab_id)

                if raw_text:
                    text = raw_text
                else:
                    return

        if include_prompts is None:
            include_prompts = args.upload_prompts

        if include_thoughts is None:
            include_thoughts = args.upload_thoughts

        if not text:
            if format_ == "raw":
                text = formats.get_raw(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )
            elif format_ == "text":
                text = formats.get_text(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )

                text = logs.text_details(text, tabconvo.convo, include_title=False)
            elif format_ == "json":
                text = formats.get_json(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )
            elif format_ == "markdown":
                text = formats.get_markdown(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                )

                text = logs.markdown_details(text, tabconvo.convo, include_title=False)

        if self.service == "harambe":
            try:
                Harambe(
                    text=text,
                    tab_id=tab_id,
                    username=args.harambe_username,
                    password=args.harambe_password,
                    after_upload=self.after_upload,
                    public=public,
                    format_=format_,
                    title=title,
                    timeout=60,
                )
            except Exception as e:
                utils.error(e)
        elif self.service == "rentry":
            if args.upload_password:
                password = args.upload_password
            else:
                password = utils.random_word()

            try:
                Rentry(
                    text=text,
                    tab_id=tab_id,
                    password=password,
                    after_upload=self.after_upload,
                    timeout=60,
                )
            except Exception as e:
                utils.error(e)
        elif self.service == "melt":
            try:
                Melt(
                    text=text,
                    title=title,
                    tab_id=tab_id,
                    after_upload=self.after_upload,
                    timeout=60,
                )
            except Exception as e:
                utils.error(e)

    def upload_text(
        self,
        title: str,
        text: str,
        after_upload: Any = None,
        on_fail: Any = None,
    ) -> None:
        tab_id = display.current_tab

        if not after_upload:
            after_upload = self.after_upload

        Melt(
            text=text,
            title=title,
            tab_id=tab_id,
            after_upload=after_upload,
            timeout=60,
            on_fail=on_fail,
        )


upload = Upload()
