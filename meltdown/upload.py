from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .args import args
from .utils import utils
from .display import display
from .melt import Melt
from .dialogs import Dialog, Commands
from .formats import formats
from .logs import logs


class Upload:
    def upload_picker(
        self, tab_id: str | None = None, mode: str = "", full: bool = False
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages(tab_id)
        ignored = display.is_ignored(tab_id)

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def action(fmt: str) -> None:
            self.title_picker(tab_id=tab_id, mode=mode, fmt=fmt)

        if mode:
            action(mode)
            return

        if not full:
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
        messages = display.has_messages(tab_id)
        ignored = display.is_ignored(tab_id)

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def action(title: str) -> None:
            self.upload(tab_id=tab_id, mode=mode, format_=fmt, title=title)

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

    def upload(
        self,
        tab_id: str | None = None,
        mode: str = "",
        format_: str = "markdown",
        title: str = "",
    ) -> None:
        text = display.get_selected_text(tab_id)
        raw_text = display.get_raw_text(tab_id)
        messages = display.has_messages(tab_id)
        ignored = display.is_ignored(tab_id)

        if not text and not raw_text:
            if (not messages) or ignored:
                return

        def procedure(
            m: str,
            fmt: str = "",
            include_prompts: bool | None = None,
            include_thoughts: bool | None = None,
            generic: bool | None = None,
        ) -> None:
            fmt = fmt or format_

            self.do_upload(
                tab_id=tab_id,
                mode=m,
                format_=fmt,
                title=title,
                include_prompts=include_prompts,
                include_thoughts=include_thoughts,
                generic=generic,
            )

        if mode in ["first", "last", "all"]:
            procedure(mode)
            return

        def action(m: str, ans: dict[str, Any]) -> None:
            Dialog.hide_all()
            toggles = ans.get("toggles", {})
            include_prompts = toggles.get(app.lang("prompts"))
            include_thoughts = toggles.get(app.lang("thoughts"))
            names = toggles.get(app.lang("names"))
            generic = not names if names is not None else None

            procedure(
                m,
                include_prompts=include_prompts,
                include_thoughts=include_thoughts,
                generic=generic,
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
            app.lang("names"): (
                not args.generic_names_uploads,
                app.lang("tip_upload_names"),
                app.lang("prompts"),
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
        title: str = "",
        include_prompts: bool | None = None,
        include_thoughts: bool | None = None,
        generic: bool | None = None,
    ) -> None:
        if not tab_id:
            tab_id = display.current_tab

        text = self.get_text(
            mode, format_, include_prompts, include_thoughts, generic, tab_id
        )

        if not text:
            return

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

    def get_text(
        self,
        mode: str = "all",
        format_: str = "markdown",
        include_prompts: bool | None = None,
        include_thoughts: bool | None = None,
        generic: bool | None = None,
        tab_id: str | None = None,
    ) -> str:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return ""

        text = display.get_selected_text(tab_id)

        if not text:
            if not tabconvo.convo.items:
                raw_text = display.get_raw_text(tab_id)

                if raw_text:
                    text = raw_text
                else:
                    return ""

        if include_prompts is None:
            include_prompts = args.upload_prompts

        if include_thoughts is None:
            include_thoughts = args.upload_thoughts

        if generic is None:
            generic = args.generic_names_uploads

        if not text:
            if format_ == "raw":
                text = formats.get_raw(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                    generic=generic,
                )
            elif format_ == "text":
                text = formats.get_text(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                    generic=generic,
                )

                text = logs.text_details(text, tabconvo.convo, include_title=False)
            elif format_ == "json":
                text = formats.get_json(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                    generic=generic,
                )
            elif format_ == "markdown":
                text = formats.get_markdown(
                    tabconvo.convo,
                    mode=mode,
                    name_mode="upload",
                    include_prompts=include_prompts,
                    include_thoughts=include_thoughts,
                    generic=generic,
                )

                text = logs.markdown_details(text, tabconvo.convo, include_title=False)

        return text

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
