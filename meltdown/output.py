from __future__ import annotations

# Standard
import re
import time
import tkinter as tk
from tkinter import ttk
from typing import Any
from collections.abc import Callable

# Modules
from .app import app
from .args import args
from .utils import utils
from .gestures import Gestures
from .dragscroll import DragScroll
from .autoscroll import autoscroll
from .filecontrol import filecontrol
from .inputcontrol import inputcontrol
from .commands import commands
from .itemops import itemops
from .dialogs import Dialog, Commands
from .menus import Menu
from .shared import shared
from .wheel import wheel


class Output(tk.Text):
    clicked_number = 0
    marker_user = "\u200b\u200b\u200b"
    marker_ai = "\u200c\u200c\u200c"
    marker_separator = "\u200d\u200d\u200d"
    marker_thinking = "\u200d\u200c\u200b"
    marker_response = "\u200b\u200c\u200d"
    marker_space = " "
    marker_prompt_end = "\u200b\u200b\u200c"
    clicked_who = ""
    words = ""
    url = ""
    script_name = ""
    max_link_command = 300

    @staticmethod
    def current_output() -> Output | None:
        from .display import display

        return display.get_current_output()

    @staticmethod
    def custom_menu(event: Any) -> None:
        from .menumanager import menumanager

        menumanager.custom_menu.show(event)

    @staticmethod
    def delete_items(mode: str = "normal") -> None:
        from .delete import delete

        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id
        arg = str(Output.clicked_number)
        delete.delete_items(tab_id=tab_id, number=arg, mode=mode)

    @staticmethod
    def select_item(number: int | None = None) -> None:
        output = Output.current_output()

        if not output:
            return

        if number is None:
            number = Output.clicked_number

        start_ln, end_ln = output.get_item_text(number)

        if start_ln == 0:
            return

        output.select_lines(start_ln, end_ln)

    @staticmethod
    def scroll_to_item(number: int | None = None) -> None:
        output = Output.current_output()

        if not output:
            return

        if number is None:
            number = Output.clicked_number

        start_ln, _ = output.get_item_text(number)

        if start_ln == 0:
            return

        output.auto_bottom = False
        output.clear_scroll_anchor()
        output.mark_set("scroll_item_mark", f"{start_ln}.0")
        output.yview(f"{start_ln}.0")

    @staticmethod
    def use_item() -> None:
        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id
        arg = str(Output.clicked_number)

        if args.use_both:
            who = "both"
        else:
            who = Output.clicked_who

        itemops.action("use", tab_id=tab_id, number=arg, who=who)

    @staticmethod
    def edit_item() -> None:
        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id
        arg = str(Output.clicked_number)
        who = Output.clicked_who

        if who not in ("user", "ai"):
            who = "user"

        itemops.action("edit", tab_id=tab_id, number=arg, who=who)

    @staticmethod
    def show_info() -> None:
        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id
        arg = str(Output.clicked_number)
        itemops.action("info", tab_id=tab_id, number=arg)

    @staticmethod
    def copy_item(who: str | None = None, last: bool = False) -> None:
        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id

        if last:
            arg = "last"

            if who is None:
                who = "both"
        else:
            arg = str(Output.clicked_number)

            if who is None:
                who = Output.clicked_who

        if not who:
            who = "both"

        itemops.action("copy", tab_id=tab_id, number=arg, who=who)

    @staticmethod
    def open_url() -> None:
        url = Output.get_url()

        if url:
            if url.startswith(("http://", "https://")):
                app.open_url(url)
            else:
                app.open_generic(url)

    @staticmethod
    def open_email() -> None:
        email = Output.get_words()

        if email:
            app.open_generic(f"mailto:{email}")

    @staticmethod
    def repeat_prompt(history_mode: str = "normal") -> None:
        output = Output.current_output()

        if not output:
            return

        tab_id = output.tab_id
        arg = str(Output.clicked_number)
        itemops.action("repeat", tab_id=tab_id, number=arg, history_mode=history_mode)

    @staticmethod
    def get_words(clean: bool = False) -> str:
        words = Output.words.strip()

        if clean:
            if (
                (words.startswith('"') and words.endswith('"'))
                or (words.startswith("'") and words.endswith("'"))
                or (words.startswith("`") and words.endswith("`"))
            ):
                words = words[1:-1]

            words = words.rstrip(":,.;!?")

        return words

    @staticmethod
    def get_url() -> str:
        return Output.url.strip()

    @staticmethod
    def use_url(mode: str = "normal") -> None:
        url = Output.get_url()

        if mode == "add":
            filecontrol.edit_files()
            filecontrol.add_file(url)
        else:
            filecontrol.set([url])
            filecontrol.edit_files()

    @staticmethod
    def use_words() -> None:
        output = Output.current_output()

        if not output:
            return

        words = Output.get_words()
        output.deselect_all()
        inputcontrol.input.smart_space()

        if args.quote_used_words:
            s_words = utils.smart_quotes(words)
        else:
            s_words = words.strip('"')

        inputcontrol.input.insert_text(s_words)
        inputcontrol.focus()

    @staticmethod
    def copy_words() -> None:
        output = Output.current_output()

        if not output:
            return

        text = Output.get_words()
        text = Output.remove_markers(text)
        output.deselect_all()
        utils.copy(text, command=True)

    @staticmethod
    def copy_url() -> None:
        output = Output.current_output()

        if not output:
            return

        url = Output.get_url()
        output.deselect_all()
        utils.copy(url, command=True)

    @staticmethod
    def copy_email() -> None:
        output = Output.current_output()

        if not output:
            return

        email = Output.get_words()
        output.deselect_all()
        utils.copy(email, command=True)

    @staticmethod
    def run_script() -> None:
        from .scripts import scripts

        if not Output.script_name:
            return

        scripts.run(Output.script_name)

    @staticmethod
    def run_url_script() -> None:
        from .scripts import scripts
        from pathlib import Path

        url = Output.get_url()

        if not url:
            return

        name = Path(url).stem
        scripts.run(name)

    @staticmethod
    def open_script() -> None:
        from .scripts import scripts

        if not Output.script_name:
            return

        scripts.open(Output.script_name)

    @staticmethod
    def copy_script() -> None:
        if not Output.script_name:
            return

        text = f"{Output.words} ({Output.script_name})"
        utils.copy(text, command=True)

    @staticmethod
    def copy_selection() -> None:
        output = Output.current_output()

        if not output:
            return

        text = Output.get_selected()
        text = Output.remove_markers(text)
        output.deselect_all()
        utils.copy(text, command=True)

    @staticmethod
    def custom_prompt(text: str) -> None:
        from .models import models

        output = Output.current_output()

        if not output:
            return

        words = output.get_selected_text()

        if not words:
            words = Output.get_words()

        output.deselect_all()

        if not words:
            return

        quoted = utils.smart_quotes(words, force=True)
        text = utils.replace_keywords(text, words=quoted)
        tab_id = output.tab_id
        models.prompt(text, tab_id)

    @staticmethod
    def explain_words() -> None:
        Output.custom_prompt(args.explain_prompt)

    @staticmethod
    def elaborate_words() -> None:
        Output.custom_prompt(args.elaborate_prompt)

    @staticmethod
    def prompt_words() -> None:
        words = Output.get_words()
        Output.do_prompt(words)

    @staticmethod
    def prompt_selection() -> None:
        words = Output.get_selected()
        Output.do_prompt(words)

    @staticmethod
    def do_prompt(words: str) -> None:
        def action(s: str) -> None:
            text = f"`{words}` > {s}"
            Output.custom_prompt(text)

        Dialog.show_input(words, lambda s: action(s))

    @staticmethod
    def get_selected() -> str:
        from .display import display

        output = Output.current_output()

        if output:
            text = output.get_all_selected_text()

            if text:
                return text

        for tab in display.tabs.values():
            if tab.output and tab.output != output:
                text = tab.output.get_all_selected_text()

                if text:
                    return text

        return ""

    @staticmethod
    def explain_selected() -> None:
        text = Output.get_selected()

        if not text:
            return

        Output.words = text
        Output.explain_words()

    @staticmethod
    def new_selected() -> None:
        text = Output.get_selected()

        if not text:
            return

        Output.words = text
        Output.new_tab()

    @staticmethod
    def search_selected() -> None:
        text = Output.get_selected()

        if not text:
            return

        Output.words = text
        Output.search_words()

    @staticmethod
    def copy_selected() -> None:
        text = Output.get_selected()

        if not text:
            return

        Output.words = text
        Output.copy_words()

    @staticmethod
    def search_words() -> None:
        output = Output.current_output()

        if not output:
            return

        words = Output.get_words()
        output.deselect_all()

        if not words:
            return

        quoted = utils.smart_quotes(words)
        app.search_text(quoted)

    @staticmethod
    def highlight_words() -> None:
        words = Output.get_words(False)
        output = Output.current_output()

        if not output:
            return

        output.highlight_text(words)

    @staticmethod
    def new_tab() -> None:
        from .display import display
        from .models import models

        output = Output.current_output()

        if not output:
            return

        words = Output.get_words()
        output.deselect_all()

        if not words:
            return

        quoted = utils.smart_quotes(words)
        text = utils.replace_keywords(args.new_prompt, words=quoted)
        tab_id = display.make_tab(no_intro=True)

        if not tab_id:
            return

        models.prompt(text, tab_id)

    @staticmethod
    def remove_markers(text: str) -> str:
        text = text.replace(Output.marker_user, "")
        text = text.replace(Output.marker_ai, "")
        text = text.replace(Output.marker_separator, "")
        text = text.replace(Output.marker_thinking, "")
        text = text.replace(Output.marker_response, "")
        text = text.replace(Output.marker_prompt_end, "")
        return text.replace(Output.marker_space, " ")

    @staticmethod
    def get_marker(key: str) -> str:
        return str(getattr(Output, f"marker_{key}"))

    def __init__(self, parent: tk.Frame, tab_id: str) -> None:
        from .snippet import Snippet

        super().__init__(parent, state="disabled", wrap="word")
        self.set_font()
        self.scrollbar = ttk.Scrollbar(parent, style="Normal.Vertical.TScrollbar")
        self.scrollbar.configure(cursor="arrow")
        self.tab_id = tab_id
        self.snippets: list[Snippet] = []
        self.auto_bottom = True
        self.update_size_after = ""
        self.checked_markers_user: list[int] = []
        self.checked_markers_ai: list[int] = []
        self.last_scroll_args: tuple[str, str] | None = None
        self.parent = parent
        self.click_x = 0
        self.click_y = 0
        self.target_scroll_amount = 0
        self.target_yview_moveto = -1.0
        self.smooth_scroll_after_id = ""
        self.raw_text = ""
        self.scroll_anchor = ""
        self.scroll_anchor_reached = False
        self.pause_formatting_until = 0.0
        self.format_streaming_after_id = ""

        self.word_tags = (
            "bold",
            "italic",
            "highlight",
            "quote",
            "header_1",
            "header_2",
            "header_3",
            "header_4",
            "header_5",
            "header_6",
        )

        self.parent.grid_rowconfigure(0, weight=1)
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_columnconfigure(1, weight=0)
        self.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

        if args.scrollbars:
            self.scrollbar.grid(row=0, column=1, sticky="ns")

        self.setup()

    def setup(self) -> None:
        from .display import display
        from .markdown import Markdown

        self.display = display
        self.markdown = Markdown(self)

        def on_tag_click(event: Any) -> None:
            if self.show_word_menu(event):
                self.deselect_all()

        if args.word_menu:
            for tag in self.word_tags:
                self.tag_bind(tag, "<ButtonRelease-1>", lambda e: on_tag_click(e))

        def on_promptlink_click(event: Any) -> None:
            self.deselect_all()
            self.promptlink_click(event)

        def on_tablink_click(event: Any) -> None:
            self.deselect_all()
            self.tablink_click(event)

        def on_scriptlink_click(event: Any) -> None:
            self.deselect_all()
            self.on_scriptlink_click(event)

        def on_filelink_click(event: Any) -> None:
            self.deselect_all()
            self.on_filelink_click(event)

        def on_commandlink_click(event: Any) -> None:
            self.deselect_all()
            self.on_commandlink_click(event)

        self.tag_bind(
            "promptlink", "<ButtonRelease-1>", lambda e: on_promptlink_click(e)
        )

        self.tag_bind("tablink", "<ButtonRelease-1>", lambda e: on_tablink_click(e))
        self.tag_bind("filelink", "<ButtonRelease-1>", lambda e: on_filelink_click(e))

        self.tag_bind(
            "commandlink", "<ButtonRelease-1>", lambda e: on_commandlink_click(e)
        )

        self.tag_bind(
            "scriptlink", "<ButtonRelease-1>", lambda e: on_scriptlink_click(e)
        )

        def on_list_click(event: Any) -> None:
            self.deselect_all()
            self.show_list_menu(event)

        if args.word_menu:
            self.tag_bind("list", "<ButtonRelease-1>", lambda e: on_list_click(e))

        self.tag_bind(
            "name_user",
            "<ButtonRelease-1>",
            lambda e: self.on_name_click(e, "user"),
        )

        self.tag_bind(
            "name_ai",
            "<ButtonRelease-1>",
            lambda e: self.on_name_click(e, "ai"),
        )

        self.bind_name_hover("name_user")
        self.bind_name_hover("name_ai")

        self.tag_bind(
            "name_user",
            "<ButtonRelease-2>",
            lambda e: self.on_name_middle_click(e, "user"),
        )

        self.tag_bind(
            "name_ai",
            "<ButtonRelease-2>",
            lambda e: self.on_name_middle_click(e, "ai"),
        )

        if args.url_menu:
            self.tag_bind("url", "<ButtonRelease-1>", lambda e: self.on_url_click(e))

        if args.email_menu:
            self.tag_bind(
                "email", "<ButtonRelease-1>", lambda e: self.on_email_click(e)
            )

        if args.link_menu:
            self.tag_bind("link", "<ButtonRelease-1>", lambda e: self.on_link_click(e))

        if args.path_menu:
            self.tag_bind("path", "<ButtonRelease-1>", lambda e: self.on_path_click(e))

        self.tag_bind(
            "response_delimiter",
            "<ButtonRelease-1>",
            lambda e: self.scroll_to_ai(e),
        )

        self.tag_bind(
            "thinking_delimeter",
            "<ButtonRelease-1>",
            lambda e: self.on_think_click(e),
        )

        self.bind("<Motion>", lambda e: self.on_motion(e))
        self.bind("<Enter>", lambda e: self.on_motion(e))

        def mousewheel_up() -> str:
            if self.yview()[0] > 0.0:
                self.pause_formatting()

            self.clear_scroll_anchor()
            self.scroll_up(True)
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def mousewheel_down() -> str:
            if not self.is_at_bottom():
                self.pause_formatting()

            self.clear_scroll_anchor()
            self.scroll_down(True)
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def scroll_up(more: bool = False) -> str:
            if self.yview()[0] > 0.0:
                self.pause_formatting()

            self.clear_scroll_anchor()
            self.scroll_up(True, more=more)
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def scroll_down(more: bool = False) -> str:
            if not self.is_at_bottom():
                self.pause_formatting()

            self.clear_scroll_anchor()
            self.scroll_down(True, more=more)
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def scroll_item_up() -> str:
            self.pause_formatting()
            self.clear_scroll_anchor()
            self.scroll_item("up")
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def scroll_item_down() -> str:
            self.pause_formatting()
            self.clear_scroll_anchor()
            self.scroll_item("down")
            autoscroll.stop(check=True, tab_id=self.tab_id)
            return "break"

        def home() -> str:
            self.pause_formatting()
            self.clear_scroll_anchor()
            self.to_top()
            autoscroll.stop(tab_id=self.tab_id)
            return "break"

        def end() -> str:
            self.pause_formatting_until = 0.0
            self.clear_scroll_anchor()
            self.to_bottom()
            autoscroll.stop(tab_id=self.tab_id)
            return "break"

        self.gestures = Gestures(self, self, self.on_right_click)
        self.bind("<Button-1>", lambda e: self.on_click_custom(e))
        self.bind("<Shift-Button-1>", lambda e: self.focus_set())
        self.bind("<B1-Motion>", lambda e: self.on_drag_custom(e))
        self.bind("<ButtonRelease-1>", lambda e: self.on_button_release(e))
        self.bind("<Double-Button-1>", lambda e: self.on_double_click(e))
        self.bind("<Triple-Button-1>", lambda e: self.on_triple_click(e))
        self.drag_scroll = DragScroll(self, self.get_drag_bottom_margin)
        self.bind("<Button-2>", lambda e: self.on_middle_click(False, False))
        self.bind("<Control-Button-2>", lambda e: self.on_middle_click(True, False))
        self.bind("<Shift-Button-2>", lambda e: self.on_middle_click(False, True))

        self.bind(
            "<Control-Shift-Button-2>", lambda e: self.on_middle_click(True, True)
        )

        # Wheel actions by modifier, as (up, down)
        wheel_actions: dict[str, tuple[Callable[[], Any], Callable[[], Any]]] = {
            "": (mousewheel_up, mousewheel_down),
            "Shift": (self.tab_left, self.tab_right),
            "Control": (self.increase_font, self.decrease_font),
            "Control-Shift": (self.move_left, self.move_right),
        }

        for modifier, (up, down) in wheel_actions.items():
            wheel.bind(
                self.bind,
                lambda e, f=up: f(),  # type: ignore
                lambda e, f=down: f(),  # type: ignore
                modifier,
            )

            # The parent only reacts when the event is not on the output itself
            wheel.bind(
                self.parent.bind,
                lambda e, f=up: f() if e.widget != self else None,  # type: ignore
                lambda e, f=down: f() if e.widget != self else None,  # type: ignore
                modifier,
            )

        self.bind("<Prior>", lambda e: scroll_up())
        self.bind("<Control-Prior>", lambda e: scroll_up(True))
        self.bind("<Shift-Prior>", lambda e: scroll_item_up())
        self.bind("<Control-KeyRelease-a>", lambda e: self.select_all())
        self.bind("<Control-d>", lambda e: self.select_next())
        self.bind("<Next>", lambda e: scroll_down())
        self.bind("<Control-Next>", lambda e: scroll_down(True))
        self.bind("<Shift-Next>", lambda e: scroll_item_down())
        self.bind("<KeyPress-Home>", lambda e: home())
        self.bind("<KeyPress-End>", lambda e: end())
        self.bind("<Configure>", lambda e: self.update_size())
        self.scrollbar.bind("<Button-1>", lambda e: self.on_scrollbar_click())
        self.scrollbar.bind("<ButtonRelease-1>", lambda e: self.on_scrollbar_release())

        def on_scroll(*args: Any) -> None:
            if self.last_scroll_args == args:
                return

            self.scroll_action(*args)

        def on_scrollbar_move(*args: Any) -> None:
            self.pause_formatting()
            self.clear_scroll_anchor()

            if self.yview()[1] <= 0.96:
                self.auto_bottom = False
            else:
                self.auto_bottom = True

            self.yview(*args)

        self.scrollbar.configure(command=on_scrollbar_move)
        self.configure(yscrollcommand=on_scroll)
        obg = args.theme_background or app.theme.output_background
        ofg = args.theme_foreground or app.theme.output_foreground

        self.configure(
            background=obg,
            foreground=ofg,
        )

        self.configure(
            border=4,
            highlightthickness=0,
            relief="flat",
            padx=0,
            pady=args.output_padding,
        )

        self.configure_tags()

        for tag in (
            *self.word_tags,
            "email",
            "url",
            "path",
            "link",
            "promptlink",
            "tablink",
            "filelink",
            "commandlink",
            "scriptlink",
            "name_user",
            "name_ai",
            "response_delimiter",
            "thinking_delimeter",
        ):
            self.tag_lower(tag)

    def update_theme(self) -> None:
        from .app import app

        obg = args.theme_background or app.theme.output_background
        ofg = args.theme_foreground or app.theme.output_foreground

        self.configure(
            background=obg,
            foreground=ofg,
        )

        self.configure_tags()

        try:
            for snippet in self.snippets:
                if hasattr(snippet, "update_theme"):
                    snippet.update_theme()
        except tk.TclError:
            pass

        try:
            if hasattr(self, "table_widgets"):
                for table in self.table_widgets.values():
                    if hasattr(table, "update_theme"):
                        table.update_theme()
        except tk.TclError:
            pass

    def set_text(self, text: str) -> None:
        text = self.check_text(text)
        self.raw_text = text
        self.enable()
        self.delete("1.0", tk.END)
        self.insert("1.0", str(text))
        self.disable()

    def insert_text(self, text: str, to_bottom: bool = True) -> None:
        text = self.check_text(text)
        self.raw_text += text
        self.enable()
        self.insert(tk.END, text)
        self.disable()

        if to_bottom:
            if self.scroll_anchor and self.check_scroll_anchor():
                pass
            else:
                self.to_bottom(True)

    def prune_widgets(self) -> None:
        """Forget snippets and tables whose widgets no longer exist."""

        # Replacing the text (like the filter does) destroys the embedded
        # widgets but leaves them listed, and touching a dead one raises an
        # error that used to stop dialogs from opening at all.
        def alive(widget: Any) -> bool:
            try:
                return bool(widget.winfo_exists())
            except tk.TclError:
                return False

        self.snippets = [s for s in getattr(self, "snippets", []) if alive(s)]
        tables = getattr(self, "table_widgets", {})

        # Trim in place, the dict is declared in reset()
        for key in [k for k, t in tables.items() if not alive(t)]:
            del tables[key]

    def dim(self) -> None:
        self.prune_widgets()
        self.configure(cursor="arrow")
        self.tag_add("dim", "1.0", tk.END)
        self.tag_raise("dim")

        try:
            for tag in [
                "url",
                "email",
                "link",
                "promptlink",
                "tablink",
                "filelink",
                "commandlink",
                "scriptlink",
                "path",
                "highlight_hover",
                "hover_underline",
            ]:
                self.tag_configure(tag, underlinefg="#777777")
        except tk.TclError:
            pass

        try:
            dim_bg = utils.get_dim_color(app.theme.output_selection_background)
            dim_fg = utils.get_dim_color(app.theme.output_selection_foreground)
            self.tag_configure("sel", background=dim_bg, foreground=dim_fg)

            self.configure(
                selectbackground=dim_bg,
                selectforeground=dim_fg,
                inactiveselectbackground=dim_bg,
            )
        except tk.TclError:
            pass

        for snippet in getattr(self, "snippets", []):
            if hasattr(snippet, "dim"):
                snippet.dim()

        for table in getattr(self, "table_widgets", {}).values():
            if hasattr(table, "dim"):
                table.dim()

    def undim(self) -> None:
        self.prune_widgets()
        self.configure(cursor="xterm")
        self.tag_remove("dim", "1.0", tk.END)

        try:
            for tag in [
                "url",
                "email",
                "link",
                "promptlink",
                "tablink",
                "filelink",
                "commandlink",
                "scriptlink",
                "path",
                "highlight_hover",
                "hover_underline",
            ]:
                self.tag_configure(tag, underlinefg="")
        except tk.TclError:
            pass

        try:
            self.tag_configure(
                "sel",
                background=app.theme.output_selection_background,
                foreground=app.theme.output_selection_foreground,
            )

            self.configure(
                selectbackground=app.theme.output_selection_background,
                selectforeground=app.theme.output_selection_foreground,
                inactiveselectbackground=app.theme.output_selection_background,
            )
        except tk.TclError:
            pass

        for snippet in getattr(self, "snippets", []):
            if hasattr(snippet, "undim"):
                snippet.undim()

        for table in getattr(self, "table_widgets", {}).values():
            if hasattr(table, "undim"):
                table.undim()

    def reset(self) -> None:
        self.raw_text = ""
        self.set_text("")
        self.snippets = []
        self.checked_markers_user = []
        self.checked_markers_ai = []
        self.original_tables: dict[str, str] = {}
        self.table_widgets: dict[str, Any] = {}
        self.table_counter = 0
        self.scroll_anchor = ""
        self.scroll_anchor_reached = False
        self.pause_formatting_until = 0.0
        self.cancel_format_streaming()

    def clear_scroll_anchor(self) -> None:
        self.scroll_anchor = ""
        self.scroll_anchor_reached = False
        self.target_yview_moveto = -1.0
        self.target_scroll_amount = 0

    def set_scroll_anchor(self) -> None:
        lines = self.get_text().split("\n")
        marker_lines = []

        for i, line in enumerate(lines):
            if line.startswith((Output.marker_user, Output.marker_ai)):
                marker_lines.append(i + 1)

        if not marker_lines:
            return

        target_line = marker_lines[-1]
        self.scroll_anchor = f"{target_line}.0"
        self.scroll_anchor_reached = False
        self.mark_set("scroll_anchor_mark", self.scroll_anchor)

    def check_scroll_anchor(self) -> bool:
        if not self.scroll_anchor:
            return False

        if time.time() < self.pause_formatting_until:
            return False

        try:
            anchor_line = int(self.index("scroll_anchor_mark").split(".")[0])
            top_line = int(self.index("@0,0").split(".")[0])

            if top_line >= anchor_line - 1:
                self.auto_bottom = False
                self.target_yview_moveto = -1.0
                self.target_scroll_amount = 0
                self.yview("scroll_anchor_mark")
                new_top_line = int(self.index("@0,0").split(".")[0])

                if new_top_line >= anchor_line:
                    self.scroll_anchor = ""
                    self.scroll_anchor_reached = True

                try:
                    autoscroll.stop(tab_id=self.tab_id)
                except Exception:
                    pass

                return True
        except tk.TclError:
            pass

        return False

    def to_top(self) -> None:
        self.auto_bottom = False

        if args.smooth_scroll:
            self.target_scroll_amount = 0
            self.target_yview_moveto = 0.0

            if not self.smooth_scroll_after_id:
                self.process_smooth_scroll()
        else:
            self.target_yview_moveto = -1.0
            self.target_scroll_amount = 0
            self.yview_moveto(0.0)

    def process_smooth_scroll(self) -> None:
        if not self.winfo_exists():
            return

        self.smooth_scroll_after_id = ""

        if self.target_scroll_amount != 0:
            step = int(self.target_scroll_amount * 0.3)

            if step == 0:
                step = 1 if self.target_scroll_amount > 0 else -1

            self.yview_scroll(step, "pixels")
            self.target_scroll_amount -= step
            y = self.yview()

            if ((step < 0) and (y[0] <= 0.0)) or ((step > 0) and self.is_at_bottom()):
                self.target_scroll_amount = 0

        if self.target_yview_moveto >= 0:
            current_y = self.yview()[0]

            if self.target_yview_moveto > 0.5:
                if self.is_at_bottom():
                    self.target_yview_moveto = -1.0
                    self.see("end")
                else:
                    diff = 1.0 - current_y

                    if diff < 0.001:
                        self.yview_scroll(1, "units")
                    else:
                        self.yview_moveto(current_y + diff * 0.2)
            elif self.target_yview_moveto < 0.5:
                if current_y <= 0.0:
                    self.target_yview_moveto = -1.0
                    self.yview_moveto(0.0)
                else:
                    diff = current_y

                    if diff < 0.001:
                        self.yview_scroll(-1, "units")
                    else:
                        self.yview_moveto(current_y - diff * 0.3)

        self.check_scroll_anchor()

        if self.target_scroll_amount != 0 or self.target_yview_moveto >= 0:
            self.smooth_scroll_after_id = app.root.after(
                16, lambda: self.process_smooth_scroll()
            )

    def to_bottom(self, check: bool = False) -> None:
        if check and (not self.auto_bottom):
            return

        self.auto_bottom = True

        if not check:
            self.clear_scroll_anchor()

        if args.smooth_scroll:
            self.target_scroll_amount = 0
            self.target_yview_moveto = 1.0

            if not self.smooth_scroll_after_id:
                self.process_smooth_scroll()
        else:
            self.target_yview_moveto = -1.0
            self.target_scroll_amount = 0

            if self.scroll_anchor:
                self.yview("scroll_anchor_mark")
                self.check_scroll_anchor()
            else:
                self.see("end")

    def is_at_bottom(self) -> bool:
        if self.yview()[1] < 0.9999:
            return False

        return self.dlineinfo("end - 1c") is not None

    def last_characters(self, n: int) -> str:
        text = self.get("1.0", "end - 1c")
        return text[-n:] if text else ""

    def text_length(self) -> int:
        return len(self.get("1.0", "end - 1c"))

    def select_all(self) -> None:
        self.tag_add("sel", "1.0", tk.END)

    def deselect_all(self) -> None:
        self.tag_remove("sel", "1.0", tk.END)

        try:
            for snippet in self.snippets:
                snippet.deselect_all()
        except tk.TclError:
            pass

    def get_text(self) -> str:
        return self.get("1.0", "end - 1c").strip()

    def get_fraction(self, num_lines: int = 1) -> float:
        lines = self.count("1.0", "end - 1c lineend", "displaylines")

        if not lines:
            return 0.0

        return float(num_lines / lines[0])

    def adjust_smart_scroll(self, direction: str) -> None:
        if not args.smart_scroll:
            return

        for _ in range(10):
            self.update_idletasks()
            top_index = self.index("@0,0")
            line = top_index.split(".")[0]

            if self.dump(f"{line}.0", f"{line}.end", window=True, image=True):
                break

            text = self.get(f"{line}.0", f"{line}.end").strip()

            if text:
                break

            if direction == "up":
                if self.yview()[0] <= 0.0:
                    break

                self.yview_scroll(-1, "units")
            else:
                if self.yview()[1] >= 1.0:
                    break

                self.yview_scroll(1, "units")

    def scroll_up(
        self, check: bool = False, more: bool = False, is_autoscroll: bool = False
    ) -> None:
        if is_autoscroll and args.smooth_autoscroll:
            self.yview_scroll(-1, "pixels")
        elif args.smart_scroll:
            self.yview(self.index("@0,0"))
            amount = -args.smart_scroll_lines

            if more:
                amount -= args.smart_scroll_lines

            self.yview_scroll(amount, "units")
            self.adjust_smart_scroll("up")
        elif args.smooth_scroll:
            amount = 0 - args.scroll_pixels

            if more:
                amount -= args.scroll_pixels

            self.target_scroll_amount += amount

            if not self.smooth_scroll_after_id:
                self.process_smooth_scroll()
        else:
            amount = 0 - args.scroll_pixels

            if more:
                amount -= args.scroll_pixels

            self.yview_scroll(amount, "pixels")

        if check:
            self.check_auto_bottom("up")

    def scroll_down(
        self, check: bool = False, more: bool = False, is_autoscroll: bool = False
    ) -> None:
        if is_autoscroll and args.smooth_autoscroll:
            self.yview_scroll(1, "pixels")
        elif args.smart_scroll:
            self.yview(self.index("@0,0"))
            amount = args.smart_scroll_lines

            if more:
                amount += args.smart_scroll_lines

            self.yview_scroll(amount, "units")
            self.adjust_smart_scroll("down")
        elif args.smooth_scroll:
            amount = args.scroll_pixels

            if more:
                amount += args.scroll_pixels

            self.target_scroll_amount += amount

            if not self.smooth_scroll_after_id:
                self.process_smooth_scroll()
        else:
            amount = args.scroll_pixels

            if more:
                amount += args.scroll_pixels

            self.yview_scroll(amount, "pixels")

        if args.bottom_magnet:
            threshold = 1.0 - self.get_fraction(args.bottom_magnet_lines)

            if self.yview()[1] >= threshold:
                self.display.to_bottom(self.tab_id)

                if check:
                    self.check_auto_bottom("down")

                return

        if check:
            self.check_auto_bottom("down")

    def get_tab(self) -> Any:
        return self.display.get_tab(self.tab_id)

    def get_drag_bottom_margin(self) -> int:
        """Height of the autohide bottom bar when it's overlaid on the output."""
        tab = self.get_tab()

        if (not tab) or (not tab.bottom):
            return 0

        try:
            if tab.bottom.winfo_manager() != "place":
                return 0

            if not tab.bottom.winfo_ismapped():
                return 0

            return int(tab.bottom.winfo_height())
        except tk.TclError:
            return 0

    def format_text(
        self,
        mode: str = "normal",
        force: bool = False,
        to_bottom: bool = True,
        to_response: bool = False,
    ) -> None:
        tab = self.get_tab()

        if not tab:
            return

        if (not force) and (not tab.modified):
            return

        if tab.mode == "ignore":
            if mode == "normal":
                return

        self.cancel_format_streaming()
        self.clean_text()
        self.enable()
        is_anchored = False

        if self.scroll_anchor_reached and (time.time() >= self.pause_formatting_until):
            try:
                anchor_line = int(self.index("scroll_anchor_mark").split(".")[0])
                top_line = int(self.index("@0,0").split(".")[0])

                if abs(top_line - anchor_line) <= 2:
                    is_anchored = True
            except tk.TclError:
                pass

        if mode == "all":
            self.markdown.format_all()
        elif mode == "last":
            self.markdown.format_last()
        elif mode.startswith("lines_"):
            start_ln = int(mode.split("_")[1])
            self.markdown.format_lines(start_ln)
        else:
            self.markdown.format()

        self.disable()
        self.update_idletasks()
        self.count("1.0", "end", "update")

        if is_anchored:

            def restore_anchor() -> None:
                try:
                    self.yview("scroll_anchor_mark")
                except tk.TclError:
                    pass

            self.after(50, restore_anchor)

        if to_response:
            if self.scroll_anchor_reached:
                self.scroll_anchor_reached = False
            else:
                self.after(150, lambda: self.scroll_item("last"))
        elif to_bottom:
            self.to_bottom(True)

    def pause_formatting(self) -> None:
        self.pause_formatting_until = time.time() + args.format_pause

    def cancel_format_streaming(self) -> None:
        if not self.format_streaming_after_id:
            return

        try:
            self.after_cancel(self.format_streaming_after_id)
        except tk.TclError:
            pass

        self.format_streaming_after_id = ""

    def schedule_format_streaming(self, delay: int) -> None:
        self.cancel_format_streaming()
        delay = max(delay, 50)

        self.format_streaming_after_id = self.after(
            delay, lambda: self.run_scheduled_format_streaming()
        )

    def run_scheduled_format_streaming(self) -> None:
        self.format_streaming_after_id = ""
        self.format_streaming()

    def scan_streaming_blocks(
        self, ai_text: str
    ) -> tuple[list[tuple[int, int]], int, list[tuple[int, int, bool]], int]:
        think_ranges: list[tuple[int, int]] = []
        fence_ranges: list[tuple[int, int, bool]] = []
        open_think_start = -1
        open_fence = ""
        open_fence_start = -1
        m_resp = Output.marker_response
        lines = ai_text.split("\n")
        last_real_idx = len(lines) - 2
        offset = 0

        for idx, line in enumerate(lines):
            line_start = offset
            line_end = offset + len(line)
            offset = line_end + 1
            has_following_newline = idx < last_real_idx

            clean = (
                line.replace(Output.marker_prompt_end, "")
                .replace(Output.marker_ai, "")
                .replace(Output.marker_user, "")
                .strip()
            )

            if open_think_start >= 0:
                if clean == shared.think_token_end:
                    think_ranges.append((open_think_start, line_end))
                    open_think_start = -1

                continue

            check_line = line

            if m_resp and check_line.startswith(m_resp):
                check_line = check_line[len(m_resp) :]

            if open_fence:
                fence_len = len(open_fence)

                close_standalone = re.match(
                    rf"^[ \t]*`{{{fence_len},}}[ \t]*$", check_line
                )

                close_same_line = has_following_newline and bool(
                    re.search(rf"{re.escape(open_fence)}[ \t]*$", check_line)
                )

                if close_standalone or close_same_line:
                    fence_ranges.append((open_fence_start, line_end, False))
                    open_fence = ""
                    open_fence_start = -1

                continue

            if clean == shared.think_token_start:
                open_think_start = line_start
                continue

            open_match = re.match(r"^[ \t]*(`{3,})(.*)$", check_line)

            if open_match:
                fence = open_match.group(1)
                rest = open_match.group(2)

                if re.search(rf"{re.escape(fence)}[ \t]*$", rest):
                    fence_ranges.append((line_start, line_end, True))
                else:
                    open_fence = fence
                    open_fence_start = line_start

        return think_ranges, open_think_start, fence_ranges, open_fence_start

    def format_streaming(self, force: bool = False) -> None:
        if not self.winfo_exists():
            return

        tab = self.get_tab()

        if not tab:
            return

        if (not force) and (not tab.streaming):
            return

        now = time.time()

        if (not force) and (now < self.pause_formatting_until):
            delay = int((self.pause_formatting_until - now) * 1000) + 50
            self.schedule_format_streaming(delay)
            return

        self.cancel_format_streaming()
        self.clean_text(skip_last=True)
        text = self.get_text()
        lines = text.split("\n")
        last_ai_line = 0

        for i, line in enumerate(lines):
            if line.startswith(Output.marker_ai):
                last_ai_line = i + 1

        if last_ai_line == 0:
            return

        ai_lines = self.markdown.get_lines(
            last_ai_line, self.markdown.last_line(), "ai"
        )

        ai_text = "\n".join(ai_lines)
        boundary = ai_text.rfind("\n\n")

        think_ranges, open_think_start, fence_ranges, open_fence_start = (
            self.scan_streaming_blocks(ai_text)
        )

        is_open_fence = False

        if open_think_start >= 0:
            if boundary > open_think_start:
                boundary = open_think_start - 1
        elif think_ranges:
            last_think_end = think_ranges[-1][1]

            if boundary < last_think_end:
                boundary = last_think_end

        if open_fence_start >= 0:
            if boundary > open_fence_start:
                boundary = open_fence_start
                is_open_fence = True
        elif fence_ranges:
            last_fence_end = fence_ranges[-1][1]
            is_inline_fence = fence_ranges[-1][2]

            if (not is_inline_fence) and (boundary < last_fence_end):
                boundary = last_fence_end

        def inside_block(pos: int) -> bool:
            if (open_think_start >= 0) and (pos >= open_think_start):
                return True

            if (open_fence_start >= 0) and (pos >= open_fence_start):
                return True

            for ts, te in think_ranges:
                if ts <= pos < te:
                    return True

            for fs, fe, _ in fence_ranges:
                if fs <= pos < fe:
                    return True

            return False

        inner_row = r"^[ \t]*\|?[^\n|]+(?:\|[^\n|]+)+\|?[ \t]*$"
        sep_row = r"^[ \t]*\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)+\|?[ \t]*$"
        table_block_pattern = rf"(?:(?:{inner_row}|{sep_row})\n?)+"

        table_matches = [
            m
            for m in re.finditer(table_block_pattern, ai_text, flags=re.MULTILINE)
            if not inside_block(m.start())
        ]

        if table_matches:
            last_table = table_matches[-1]
            trailing_text = ai_text[last_table.end() :]

            if trailing_text.count("\n") < 2:
                if boundary > last_table.start():
                    boundary = last_table.start() - 1

        list_pattern = r"(?:^[ \t]*(?:[*-]|\d+[.)])[ \t]+[^\n]+(?:\n[ \t]*(?:[*-]|\d+[.)])[ \t]+[^\n]+)*)"

        list_matches = [
            m
            for m in re.finditer(list_pattern, ai_text, flags=re.MULTILINE)
            if not inside_block(m.start())
        ]

        if list_matches:
            last_list = list_matches[-1]
            trailing_text = ai_text[last_list.end() :]

            if not trailing_text.strip():
                if boundary > last_list.start():
                    boundary = last_list.start() - 1

        if boundary < 0:
            return

        boundary_lines = ai_text[:boundary].count("\n")
        match = re.match(r"\n*", ai_text[boundary:])

        if match and len(match.group(0)) > 0:
            boundary_lines += len(match.group(0)) - 1

        safe_end_ln = last_ai_line + boundary_lines

        if is_open_fence:
            safe_end_ln -= 1

        if safe_end_ln < last_ai_line:
            return

        is_anchored = False
        saved_view = ""
        top_y_before = 0

        if not self.auto_bottom:
            try:
                saved_view = self.index("@0,0")
                dinfo = self.dlineinfo(saved_view)

                if dinfo:
                    top_y_before = dinfo[1]
            except tk.TclError:
                pass

        self.enable()

        if self.scroll_anchor_reached and (time.time() >= self.pause_formatting_until):
            try:
                anchor_line = int(self.index("scroll_anchor_mark").split(".")[0])
                top_line = int(self.index("@0,0").split(".")[0])

                if abs(top_line - anchor_line) <= 2:
                    is_anchored = True
            except tk.TclError:
                pass

        self.markdown.format_streaming(safe_end_ln)
        self.disable()
        self.update_idletasks()
        self.count("1.0", "end", "update")

        if is_anchored:

            def restore_anchor() -> None:
                try:
                    self.yview("scroll_anchor_mark")
                except tk.TclError:
                    pass

            self.after(50, restore_anchor)
        elif self.auto_bottom:
            self.to_bottom(True)
        elif saved_view:
            try:
                self.yview(saved_view)
                dinfo = self.dlineinfo(saved_view)

                if dinfo:
                    top_y_after = dinfo[1]
                    diff = top_y_after - top_y_before

                    if diff != 0:
                        self.yview_scroll(diff, "pixels")
            except tk.TclError:
                pass

    def update_font(self) -> None:
        self.set_font()
        self.configure_tags()
        self.update_snippet_fonts()

    def update_size(self) -> None:
        if not self.winfo_exists():
            return

        if self.update_size_after:
            app.root.after_cancel(self.update_size_after)

        self.update_size_after = app.root.after(100, lambda: self.do_update_size())

    def do_update_size(self) -> None:
        self.update_size_after = ""

        # The tab can be closed while this was waiting to run
        if not self.winfo_exists():
            return

        try:
            for snippet in self.snippets:
                snippet.update_size()
        except tk.TclError:
            pass

        try:
            if hasattr(self, "table_widgets"):
                for table in self.table_widgets.values():
                    if hasattr(table, "update_size"):
                        table.update_size()
        except tk.TclError:
            pass

        self.configure(padx=0)
        self.master.configure(background=self.cget("background"))  # type: ignore
        max_width = getattr(args, "max_output_width", 0)
        current_pad = self.grid_info().get("padx", 0)

        try:
            if isinstance(current_pad, tuple):
                right_pad = int(current_pad[-1])
            elif isinstance(current_pad, str):
                parts = current_pad.split()
                right_pad = int(parts[-1])
            else:
                right_pad = int(current_pad)
        except (ValueError, IndexError, TypeError):
            right_pad = 0

        available_width = self.winfo_width() + right_pad

        if max_width and available_width > max_width:
            pad = available_width - max_width
            self.grid_configure(padx=(0, pad))
        else:
            self.grid_configure(padx=(0, 0))

        self.update_scroll()

    def check_auto_bottom(self, direction: str) -> None:
        if direction == "up":
            self.auto_bottom = False
        elif direction == "down":
            if self.is_at_bottom():
                self.auto_bottom = True

    def enable(self) -> None:
        if self.cget("state") != "normal":
            self.configure(state="normal")

    def disable(self) -> None:
        if self.cget("state") != "disabled":
            self.configure(state="disabled")

    def copy_all(self) -> None:
        text = self.get_text()
        text = Output.remove_markers(text)
        utils.copy(text, command=True)

    def copy_items_or_all(self) -> None:
        from .display import display
        from .formats import formats

        if display.has_messages():
            formats.copy_text()
        else:
            self.copy_all()

    def prompt(
        self, who: str, data: dict[str, Any] | None = None, to_bottom: bool = True
    ) -> None:
        from .display import display

        prompt = display.get_prompt(who, tab_id=self.tab_id, data=data)
        self.print(prompt, to_bottom=to_bottom)
        start_index = self.index(f"end - {len(prompt) + 1}c")
        end_search = self.search(Output.marker_prompt_end, start_index, stopindex="end")

        if end_search:
            self.tag_add(f"name_{who}", start_index, end_search)
        else:
            d = utils.delimiter()
            n = len(d) + 2
            end_index = self.index(f"end - {n}c")
            self.tag_add(f"name_{who}", start_index, end_index)

    def print(self, text: str, to_bottom: bool = True) -> None:
        left = ""
        last_line_index = self.index("end - 2l")
        elements = self.dump(last_line_index, "end - 1c", window=True)
        widget_above = False

        for element in elements:
            if element[0] == "window":
                widget_above = True
                break

        if widget_above:
            if self.last_characters(1) == "\n":
                left = "\n"
            else:
                left = "\n\n"
        elif len(self.get_text()):
            last_chars = self.last_characters(2).strip(" ")

            if last_chars:
                if last_chars == "\n\n":
                    pass
                elif (last_chars == "\n") or (last_chars[-1] == "\n"):
                    left = "\n"
                else:
                    left = "\n\n"

        text = left + text
        self.insert_text(text, to_bottom=to_bottom)

        if to_bottom:
            self.to_bottom(True)

    def get_tagwords(self, tag: str, event: Any) -> str:
        current_index = event.widget.index(tk.CURRENT)
        char = event.widget.get(current_index)

        if char == "\n":
            return ""

        ranges = event.widget.tag_ranges(tag)

        for i in range(0, len(ranges), 2):
            start, end = ranges[i], ranges[i + 1]

            if event.widget.compare(
                start, "<=", current_index
            ) and event.widget.compare(current_index, "<", end):
                cur_line = int(str(current_index).split(".")[0])
                start_line = int(str(start).split(".")[0])

                tagged_text = event.widget.get(start, end)
                tagged_lines = tagged_text.split("\n")

                return tagged_lines[cur_line - start_line] or ""

        return ""

    def get_link_url(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("link_")), None)

        if link_tag:
            return Markdown.get_url(link_tag)

        return None

    def get_filelink_path(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("filelink_")), None)

        if link_tag:
            return Markdown.get_filelink_path(link_tag)

        return None

    def get_promptlink_path(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("promptlink_")), None)

        if link_tag:
            return Markdown.get_promptlink_path(link_tag)

        return None

    def get_tablink_path(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("tablink_")), None)

        if link_tag:
            return Markdown.get_tablink_path(link_tag)

        return None

    def get_commandlink_path(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("commandlink_")), None)

        if link_tag:
            return Markdown.get_commandlink_path(link_tag)

        return None

    def get_scriptlink_path(self, event: Any) -> str | None:
        from .markdown import Markdown

        tags = event.widget.tag_names(tk.CURRENT)
        link_tag = next((tag for tag in tags if tag.startswith("scriptlink_")), None)

        if link_tag:
            return Markdown.get_scriptlink_path(link_tag)

        return None

    def get_action_tag(self, tags: tuple[str, ...]) -> str:
        for tag in tags:
            if tag in self.word_tags:
                return tag

        for tag in (
            "url",
            "path",
            "link",
            "list",
            "promptlink",
            "tablink",
            "filelink",
            "commandlink",
            "scriptlink",
        ):
            if tag in tags:
                return tag

        return ""

    def get_selected_text(self, widget: tk.Text | None = None) -> str:
        if not widget:
            widget = self

        try:
            ranges = widget.tag_ranges(tk.SEL)

            if not ranges:
                return ""

            texts = [
                widget.get(ranges[i], ranges[i + 1]) for i in range(0, len(ranges), 2)
            ]

            return "\n".join(texts)
        except tk.TclError:
            return ""

    def get_all_selected_text(self) -> str:
        text = self.get_selected_text()

        if not text:
            try:
                for snippet in self.snippets:
                    text = snippet.get_selected_text()

                    if text:
                        break
            except tk.TclError:
                pass

        if not text:
            if hasattr(self, "table_widgets"):
                for table in self.table_widgets.values():
                    if hasattr(table, "get_selected_text"):
                        try:
                            text = table.get_selected_text()

                            if text:
                                break
                        except tk.TclError:
                            pass

        return text

    def select_next(self, event: Any = None) -> str:
        try:
            ranges = self.tag_ranges("sel")

            if not ranges:
                return ""

            if len(ranges) == 2:
                self.initial_sel = (str(ranges[0]), str(ranges[1]))
                self.last_search_pos = str(ranges[1])

            if getattr(self, "initial_sel", None) is None:
                self.initial_sel = (str(ranges[0]), str(ranges[1]))

            if getattr(self, "last_search_pos", None) is None:
                self.last_search_pos = str(ranges[-1])

            text_to_search = self.get(self.initial_sel[0], self.initial_sel[1])

            def find_next_unselected(start_pos: str, stop_pos: str) -> str | None:
                curr = start_pos

                while True:
                    match_pos = self.search(
                        text_to_search, curr, stopindex=stop_pos, nocase=False
                    )

                    if not match_pos:
                        return None

                    if "sel" not in self.tag_names(match_pos):
                        return match_pos

                    curr = f"{match_pos}+{len(text_to_search)}c"

            pos = find_next_unselected(self.last_search_pos, tk.END)

            if not pos:
                pos = find_next_unselected("1.0", self.initial_sel[0])

            if pos:
                end_pos = f"{pos}+{len(text_to_search)}c"
                self.tag_add("sel", pos, end_pos)
                self.see(pos)
                self.last_search_pos = end_pos
            else:
                self.see(self.initial_sel[0])

            return "break"
        except tk.TclError:
            return ""

    def show_word_menu(
        self, event: Any, widget: tk.Text | None = None, consider_tags: bool = True
    ) -> bool:
        from .menumanager import menumanager
        from .keyboard import keyboard

        if not args.word_menu:
            return False

        if not widget:
            widget = self

        current_index = widget.index(tk.CURRENT)
        seltext = self.get_selected_text(widget)
        tags = widget.tag_names(current_index)
        tag_words = ""
        tag = self.get_action_tag(tags)

        if tag:
            tag_words = self.get_tagwords(tag, event).strip()

        if consider_tags:
            for tag in tags:
                if tag == "name_user":
                    self.on_name_click(event, "user")
                    return True

                if tag == "name_ai":
                    self.on_name_click(event, "ai")
                    return True

                if tag == "url":
                    self.on_url_click(event)
                    return True

                if tag == "path":
                    self.on_path_click(event)
                    return True

        Output.words = ""

        if seltext and tag_words:
            Output.words = seltext.strip()
        elif consider_tags and tags:
            Output.words = tag_words

        if not Output.words:
            if seltext:
                menumanager.selection_menu.show(event)
                return True

            return False

        if keyboard.ctrl:
            Output.explain_words()
            return True

        if keyboard.shift:
            Output.use_words()
            return True

        menumanager.word_menu.show(event)
        return True

    def show_list_menu(self, event: Any) -> None:
        from .menumanager import menumanager

        if not args.list_menu:
            return

        current_index = self.index(tk.CURRENT)
        line = int(current_index.split(".")[0])
        text = self.get(f"{line}.0", f"{line}.end")
        parts = text.split(" ", 1)

        if len(parts) < 2:
            return

        Output.words = parts[1].strip()

        if not Output.words:
            return

        menumanager.word_menu.show(event)

    def on_motion(self, event: Any = None) -> None:
        current_index = self.index(tk.CURRENT)
        char = self.get(current_index)

        if char == "\n":
            self.configure(cursor="arrow")
            return

        tags = self.tag_names(current_index)
        exclude = ("sel", "indent_ordered", "indent_unordered")

        if tags:
            if all(tag in exclude for tag in tags):
                self.configure(cursor="xterm")
            elif (
                (args.word_menu and any(tag in self.word_tags for tag in tags))
                or (args.email_menu and any(tag in ["email"] for tag in tags))
                or (args.url_menu and any(tag in ["url"] for tag in tags))
                or (args.link_menu and any(tag in ["link"] for tag in tags))
                or (args.path_menu and any(tag in ["path"] for tag in tags))
                or (
                    args.name_menu
                    and any(tag in ["name_user", "name_ai"] for tag in tags)
                )
                or (args.list_menu and any(tag in ["list"] for tag in tags))
                or any(
                    tag
                    in [
                        "promptlink",
                        "tablink",
                        "filelink",
                        "commandlink",
                        "scriptlink",
                        "response_delimiter",
                        "thinking_delimeter",
                    ]
                    for tag in tags
                )
            ):
                self.configure(cursor="hand2")
            else:
                self.configure(cursor="xterm")
        else:
            self.configure(cursor="xterm")

    def get_snippet_index(self, index: int) -> str:
        num = 0

        for element in self.dump("1.0", "end"):
            if element[0] == "window":
                if num == index:
                    return element[2]

                num += 1

        return "1.0"

    def get_snippet_index_2(self, snippet: tk.Widget) -> tuple[str, int]:
        index = 0
        snippet_str = str(snippet)

        for element in self.dump("1.0", "end"):
            if element[0] == "window":
                window_name = element[1]

                if snippet_str == window_name or snippet_str.startswith(
                    window_name + "."
                ):
                    return element[2], index

                index += 1

        return ("1.0", 0)

    def find_text(self, query: str) -> str:
        return self.search(query, "1.0", tk.END, regexp=True, nocase=True)

    def get_markers(
        self, force_all: bool = False, append: bool = True
    ) -> list[dict[str, Any]]:
        markers = []
        lines = self.get_text().split("\n")
        number_user = 0
        number_ai = 0

        for i, line in enumerate(lines):
            start_ln = i + 1

            if line.startswith(Output.marker_user):
                number_user += 1

                if not force_all:
                    if number_user in self.checked_markers_user:
                        continue

                if append:
                    self.checked_markers_user.append(number_user)

                markers.append({"who": "user", "line": start_ln})
            elif line.startswith(Output.marker_ai):
                number_ai += 1

                if not force_all:
                    if number_ai in self.checked_markers_ai:
                        continue

                if append:
                    self.checked_markers_ai.append(number_ai)

                markers.append({"who": "ai", "line": start_ln})

        return markers

    def reset_drag(self) -> None:
        self.gestures.reset_drag()

        try:
            for snippet in self.snippets:
                snippet.gestures.reset_drag()
        except tk.TclError:
            pass

    def on_right_click(self, event: Any, widget: tk.Text | None = None) -> None:
        from .menumanager import menumanager

        if not self.show_word_menu(event, widget, consider_tags=False):
            menumanager.tab_menu.show(event)

    def on_click(self) -> None:
        app.root.focus_set()
        app.hide_all()
        self.deselect_all()
        self.reset_drag()
        self.remove_highlights()
        self.display.unpick()
        inputcontrol.input.deselect_all()

    def on_click_custom(self, event: Any) -> None:
        self.click_x = event.x
        self.click_y = event.y
        self.mark_set("sel_anchor", f"@{event.x},{event.y}")
        self.on_click()

    def on_drag_custom(self, event: Any) -> str:
        if Menu.current_menu:
            return "break"

        if Menu.hide_date > 0:
            if (utils.now() - Menu.hide_date) < args.highlight_protection:
                return "break"

        if Dialog.current():
            return "break"

        if Dialog.hide_date > 0:
            if (utils.now() - Dialog.hide_date) < args.highlight_protection:
                return "break"

        if not self.tag_ranges("sel"):
            dx = abs(event.x - self.click_x)
            dy = abs(event.y - self.click_y)

            if (dx < args.highlight_threshold) and (dy < args.highlight_threshold):
                return "break"

        # Edge scrolling is handled smoothly by DragScroll
        if (event.y < 0) or (event.y > self.winfo_height()):
            self.clear_scroll_anchor()

        return ""

    def on_button_release(self, event: Any) -> None:
        selected = self.get_selected_text()

        if selected and not selected.strip():
            self.deselect_all()

    def on_double_click(self, event: Any) -> str:
        import re

        index = self.index(f"@{event.x},{event.y}")
        line_num = index.split(".")[0]
        tk_col = int(index.split(".")[1])
        line_text = self.get(f"{line_num}.0", f"{line_num}.end")

        # Tk columns differ from Python indices on Tk 8 when emojis are present
        def to_tk_col(py_col: int) -> int:
            return utils.tk_len(line_text[:py_col])

        py_col = utils.tk_col_to_py(line_text, tk_col)

        for match in re.finditer(r"\w+|[^\w\s]+", line_text):
            if match.start() <= py_col <= match.end():
                tk_start = to_tk_col(match.start())
                tk_end = to_tk_col(match.end())
                self.deselect_all()
                self.tag_add("sel", f"{line_num}.{tk_start}", f"{line_num}.{tk_end}")
                self.mark_set("sel_anchor", f"{line_num}.{tk_start}")
                return "break"

        return "break"

    def on_triple_click(self, event: Any) -> str:
        index = self.index(f"@{event.x},{event.y}")
        line_num = index.split(".")[0]

        self.deselect_all()
        self.tag_add("sel", f"{line_num}.0", f"{line_num}.end")
        self.mark_set("sel_anchor", f"{line_num}.0")
        return "break"

    def on_middle_click(self, ctrl: bool = False, shift: bool = False) -> str:
        from .commands import commands

        if ctrl and shift:
            if args.on_ctrl_shift_middle_click:
                commands.exec(args.on_ctrl_shift_middle_click)
                return "break"
        elif ctrl:
            if args.on_ctrl_middle_click:
                commands.exec(args.on_ctrl_middle_click)
                return "break"
        elif shift:
            if args.on_shift_middle_click:
                commands.exec(args.on_shift_middle_click)
                return "break"

        return ""

    def tab_left(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.tab_left()
        return "break"

    def tab_right(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.tab_right()
        return "break"

    def increase_font(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.increase_font()
        return "break"

    def decrease_font(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.decrease_font()
        return "break"

    def move_left(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.move_tab_left()
        return "break"

    def move_right(self) -> str:
        if not args.display_wheel:
            return ""

        self.display.move_tab_right()
        return "break"

    def on_name_click(self, event: Any, who: str) -> None:
        from .menumanager import menumanager
        from .keyboard import keyboard

        self.deselect_all()

        if not args.name_menu:
            return

        number = self.get_number()

        if number == 0:
            return

        Output.clicked_number = number
        Output.clicked_who = who

        if keyboard.ctrl or keyboard.shift:
            Output.select_item()
            return

        menumanager.item_menu.show(event)

    def on_name_middle_click(self, event: Any, who: str) -> None:
        self.deselect_all()
        number = self.get_number()

        if number == 0:
            return

        Output.clicked_number = number
        Output.clicked_who = who
        Output.delete_items()

    def get_number(self) -> int:
        line_number = int(self.index("current").split(".")[0])
        count = 0
        expected_ai = False

        for i in range(1, line_number + 1):
            line = self.get(f"{i}.0", f"{i}.end")

            if line.startswith(Output.marker_user):
                count += 1
                expected_ai = True
            elif line.startswith(Output.marker_ai):
                if expected_ai:
                    expected_ai = False
                else:
                    count += 1

        return count

    def last_number(self) -> int:
        num_lines = self.get_num_lines() + 1
        count = 0
        expected_ai = False

        for i in range(1, num_lines):
            line = self.get(f"{i}.0", f"{i}.end")

            if line.startswith(Output.marker_user):
                count += 1
                expected_ai = True
            elif line.startswith(Output.marker_ai):
                if expected_ai:
                    expected_ai = False
                else:
                    count += 1

        return count

    def separate(self) -> None:
        from .markdown import Markdown

        if args.separators:
            separator = Output.marker_separator + Markdown.separator
        else:
            separator = Output.marker_separator

        self.print(separator)
        last_line = self.index("end - 1c").split(".")[0]
        self.tag_add("separator", f"{last_line}.0", "end - 1c")

    def select_lines(self, start_ln: int, end_ln: int) -> None:
        self.tag_add("sel", f"{start_ln}.0", f"{end_ln}.end")

    def get_item_text(self, number: int) -> tuple[int, int]:
        lines = self.get_text().split("\n")
        start_ln = 0
        end_ln = 0
        count = 0
        expected_ai = False

        for i, line in enumerate(lines):
            is_start = False

            if line.startswith(Output.marker_user):
                count += 1
                expected_ai = True
                is_start = True
            elif line.startswith(Output.marker_ai):
                if expected_ai:
                    expected_ai = False
                else:
                    count += 1
                    is_start = True

            if is_start:
                if start_ln == 0:
                    if count == number:
                        start_ln = i + 1
                else:
                    end_ln = i
                    break
            elif line.startswith(Output.marker_separator):
                if start_ln > 0:
                    end_ln = i
                    break

        if start_ln == 0:
            return (0, 0)

        if end_ln == 0:
            end_ln = len(lines)

        return start_ln, end_ln

    def configure_tags(self) -> None:
        self.configure(
            selectbackground=app.theme.output_selection_background,
            selectforeground=app.theme.output_selection_foreground,
            inactiveselectbackground=app.theme.output_selection_background,
        )

        self.tag_configure(
            "sel",
            background=app.theme.output_selection_background,
            foreground=app.theme.output_selection_foreground,
        )

        try:
            self.tag_configure("dim", foreground="#777777", underlinefg="#777777")
        except tk.TclError:
            self.tag_configure("dim", foreground="#777777")

        self.add_effects("bold")
        self.add_effects("italic")
        self.add_effects("highlight")
        self.add_effects("quote")
        self.add_effects("list")
        self.add_effects("email")
        self.add_effects("url")
        self.add_effects("link")
        self.add_effects("promptlink")
        self.add_effects("tablink")
        self.add_effects("filelink")
        self.add_effects("commandlink")
        self.add_effects("scriptlink")
        self.add_effects("path")
        self.add_effects("header_1", app.theme.get_header_size(1))
        self.add_effects("header_2", app.theme.get_header_size(2))
        self.add_effects("header_3", app.theme.get_header_size(3))
        self.add_effects("header_4", app.theme.get_header_size(4))
        self.add_effects("header_5", app.theme.get_header_size(5))
        self.add_effects("header_6", app.theme.get_header_size(6))
        self.add_effects("table")
        self.add_effects("highlight_2")

        try:
            color = args.theme_effect_color or app.theme.effect_color
            hover_color = utils.get_hover_color(color)
            self.tag_configure("highlight_hover", foreground=hover_color)

            if "background" in getattr(args, "highlight_effects", ""):
                bg_color = app.theme.find_match_background
                hover_bg = utils.get_hover_color(bg_color)
                self.tag_configure("highlight_hover", background=hover_bg)
        except Exception as e:
            utils.error(e)
            self.tag_configure("highlight_hover", underline=True)

        self.tag_raise("highlight_hover")
        self.tag_configure("hover_underline", underline=True)
        self.tag_raise("hover_underline")
        self.tag_configure("separator", font=app.theme.get_separator_font())
        ind1 = "0c"
        ind2 = "0.33c"

        try:
            self.tag_configure(
                "indent_ordered",
                lmargin1=ind1,
                lmargin2=ind2,
                lmargincolor=app.theme.output_background,
            )

            self.tag_configure(
                "indent_unordered",
                lmargin1=ind1,
                lmargin2=ind2,
                lmargincolor=app.theme.output_background,
            )
        except tk.TclError:
            self.tag_configure("indent_ordered", lmargin1=ind1, lmargin2=ind2)
            self.tag_configure("indent_unordered", lmargin1=ind1, lmargin2=ind2)

        if args.colors:
            user_color = args.theme_user_color or app.theme.user_color
            ai_color = args.theme_ai_color or app.theme.ai_color
            self.tag_configure("name_user", foreground=user_color)
            self.tag_configure("name_ai", foreground=ai_color)

            user_hover_color = utils.get_hover_color(user_color)
            ai_hover_color = utils.get_hover_color(ai_color)
            self.tag_configure("name_user_hover", foreground=user_hover_color)
            self.tag_configure("name_ai_hover", foreground=ai_hover_color)
            self.tag_raise("name_user_hover")
            self.tag_raise("name_ai_hover")

    def add_effects(self, tag: str, size: int | None = None) -> None:
        effects = getattr(args, f"{tag}_effects").split("_")
        f_effects = ("bold", "italic")
        l_effects = [effect for effect in effects if effect in f_effects]
        s_effects = " ".join(list(set(l_effects)))
        font_family = "monospace" if "monospace" in effects else "normal"

        if (
            s_effects
            or (font_family == "monospace")
            or (size is not None)
            or ("normal" in effects)
        ):
            self.tag_configure(
                tag, font=app.theme.get_custom_font(font_family, s_effects, size)
            )

        if "color" in effects:
            effect_color = args.theme_effect_color or app.theme.effect_color
            self.tag_configure(tag, foreground=effect_color)
            self.bind_hover(tag)

        if "background" in effects:
            self.tag_configure(tag, background=app.theme.find_match_background)
            self.tag_configure(tag, foreground=app.theme.find_match_foreground)

        if "underline" in effects:
            self.tag_configure(tag, underline=True)

    def set_font(self) -> None:
        self.configure(font=app.theme.get_output_font())

    def update_snippet_fonts(self) -> None:
        try:
            for snippet in self.snippets:
                snippet.update_font()
        except tk.TclError:
            pass

        try:
            if hasattr(self, "table_widgets"):
                for table in self.table_widgets.values():
                    if hasattr(table, "update_font"):
                        table.update_font()
        except tk.TclError:
            pass

    def scroll_action(self, *args: Any) -> None:
        self.last_scroll_args = args
        self.display.check_scroll_buttons(tab_id=self.tab_id)
        self.scrollbar.set(*args)

    def update_scroll(self) -> None:
        if self.last_scroll_args:
            self.scroll_action(*self.last_scroll_args)

    def on_scrollbar_click(self) -> None:
        app.hide_all()
        autoscroll.stop(check=True, tab_id=self.tab_id)

    def on_scrollbar_release(self) -> None:
        if args.smart_scroll:
            self.yview(self.index("@0,0"))
            self.adjust_smart_scroll("down")

    def get_num_lines(self) -> int:
        return int(self.index("end - 1c").split(".")[0])

    def get_num_chars(self) -> int:
        return len(self.get_text())

    def on_url_click(self, event: Any) -> None:
        from .keyboard import keyboard
        from .menumanager import menumanager

        if not args.url_menu:
            return

        Output.url = self.get_tagwords("url", event)

        if keyboard.ctrl:
            Output.open_url()
            return

        menumanager.url_menu.show(event)

    def on_email_click(self, event: Any) -> None:
        from .keyboard import keyboard
        from .menumanager import menumanager

        if not args.email_menu:
            return

        Output.words = self.get_tagwords("email", event)

        if keyboard.ctrl:
            Output.open_email()
            return

        menumanager.email_menu.show(event)

    def on_scriptlink_click(self, event: Any) -> None:
        from .menumanager import menumanager

        path = self.get_scriptlink_path(event)

        if not path:
            return

        Output.words = self.get_tagwords("scriptlink", event).strip()
        Output.script_name = path
        menumanager.script_menu.show(event)

    def on_link_click(self, event: Any) -> None:
        from .keyboard import keyboard
        from .menumanager import menumanager

        if not args.link_menu:
            return

        url = self.get_link_url(event)

        if not url:
            return

        Output.words = self.get_tagwords("link", event)
        Output.url = url

        if keyboard.ctrl:
            Output.open_url()
            return

        menumanager.link_menu.show(event)

    def on_path_click(self, event: Any) -> None:
        from .keyboard import keyboard
        from .menumanager import menumanager

        if not args.path_menu:
            return

        Output.url = self.get_tagwords("path", event)

        if keyboard.ctrl:
            Output.open_url()
            return

        menumanager.url_menu.show(event)

    def promptlink_click(self, event: Any) -> None:
        from .models import models

        text = self.get_promptlink_path(event)

        if not text:
            return

        cmd, arguments = commands.split_command(text)

        if cmd:
            label = self.get_tagwords("promptlink", event)
            self.run_link_command(label, text, lambda: commands.run(cmd, arguments))
        else:
            models.prompt(text, self.tab_id)

    def on_filelink_click(self, event: Any) -> None:
        from .keyboard import keyboard
        from .menumanager import menumanager

        path = self.get_filelink_path(event)

        if not path:
            return

        Output.words = self.get_tagwords("filelink", event)
        Output.url = path

        if keyboard.ctrl:
            Output.open_url()
            return

        menumanager.url_menu.show(event)

    def tablink_click(self, event: Any) -> None:
        from .display import display

        convo_id = self.get_tablink_path(event)

        if not convo_id:
            return

        tab = display.get_tab_by_conversation_id(convo_id)

        if tab:
            display.select_tab(tab.tab_id)

    def on_commandlink_click(self, event: Any) -> None:
        from .commands import commands

        path = self.get_commandlink_path(event)

        if not path:
            return

        label = self.get_tagwords("commandlink", event)
        self.run_link_command(label, path, lambda: commands.exec(path))

    def run_link_command(self, label: str, command: str, action: Any) -> None:
        """Run the command of a clicked link, asking first when the link hides it."""

        # These links can be written by the model, and the label can hide
        # what really runs (commands can launch programs or upload the
        # conversation), so show the command first unless it is the label.
        # Long runs of spaces could push a chained command out of view, in
        # the label or in the dialog, so what is shown has them collapsed
        # and a command written that way is never run without asking.
        shown = " ".join(command.split())
        plain = (label.strip() == command.strip()) and (shown == command.strip())

        if plain and (len(shown) <= self.max_link_command):
            action()
            return

        title = app.lang("commandlink_confirm")

        if len(shown) <= self.max_link_command:
            Dialog.show_confirm(f"{title}\n{shown}", lambda: action())
            return

        # Too long for the confirm dialog, which used to show only the
        # start of it. The message box can be scrolled to read all of it.
        cmds = Commands()
        cmds.add(app.lang("cmd_cancel"), lambda a: None)
        Dialog.show_msgbox(title, shown, commands=cmds, cmd_ok=lambda a: action())

    # Remove lines with only whitespace
    # They mess with the markdown regex
    def clean_text(self, skip_last: bool = False) -> None:
        text = self.get("1.0", "end - 1c")
        lines = text.split("\n")
        limit = len(lines) - 1 if skip_last else len(lines)

        for i in range(limit):
            line = lines[i]

            if line and line.strip() == "":
                start_index = f"{i + 1}.0"
                end_index = f"{i + 1}.end"
                elements = self.dump(start_index, end_index, window=True)
                has_window = any(e[0] == "window" for e in elements)

                if not has_window:
                    self.enable()
                    self.delete(start_index, end_index)
                    self.disable()

    def delete_line(self, line: int) -> None:
        start_index = f"{line}.0"
        end_index = f"{line}.end"

        self.enable()
        self.delete(start_index, end_index)
        self.disable()

    def remove_last_ai(self) -> None:
        lines = list(reversed(self.get_text().split("\n")))

        for i, line in enumerate(lines):
            if line.startswith(Output.marker_ai):
                self.delete_line(len(lines) - i)
                break

    def filter_text(self, text: str) -> None:
        from .display import display

        display.refresh(self.tab_id)

        if not text:
            return

        text = text.strip().lower()
        all_text = self.get("1.0", "end - 1c")
        lines = all_text.split("\n")
        filtered_lines = [line for line in lines if text in line.lower()]
        filtered_text = "\n".join(filtered_lines)
        self.set_text(filtered_text)

    def count_snippets(self) -> int:
        window_list = self.window_names()
        return len(window_list)

    def remove_highlights(self) -> None:
        self.tag_remove("highlight_2", "1.0", "end")

    def highlight_text(self, words: str) -> None:
        self.markdown.highlight_text(words)

    def scroll_item(self, direction: str = "down") -> None:
        lines = self.get_text().split("\n")
        marker_lines = []

        for i, line in enumerate(lines):
            if line.startswith(
                (Output.marker_user, Output.marker_ai, Output.marker_response)
            ):
                marker_lines.append(i + 1)

        if not marker_lines:
            return

        top_line = int(self.index("@0,0").split(".")[0])

        try:
            current_line = int(self.index("scroll_item_mark").split(".")[0])
        except tk.TclError:
            current_line = top_line

        if abs(current_line - top_line) > 1:
            current_line = top_line

        target_line = None

        if direction == "last":
            target_line = marker_lines[-1]
        elif direction == "down":
            for line_num in marker_lines:
                if line_num > current_line:
                    target_line = line_num
                    break
        else:
            for line_num in reversed(marker_lines):
                if line_num < current_line:
                    target_line = line_num
                    break

        if target_line is None:
            if direction == "up":
                self.to_top()
            else:
                self.to_bottom()

            return

        self.auto_bottom = False
        self.target_yview_moveto = -1.0
        self.target_scroll_amount = 0
        self.mark_set("scroll_item_mark", f"{target_line}.0")
        self.yview(f"{target_line}.0")

    def scroll_to_ai(self, event: Any) -> None:
        self.deselect_all()
        self.auto_bottom = False
        self.clear_scroll_anchor()

        try:
            autoscroll.stop(tab_id=self.tab_id)
        except Exception:
            pass

        current_line = int(self.index("current").split(".")[0])
        lines = self.get("1.0", "end - 1c").split("\n")
        target_line = None

        for i in range(current_line - 1, -1, -1):
            if i < len(lines) and Output.marker_ai in lines[i]:
                target_line = i + 1
                break

        if target_line:
            self.yview(f"{target_line}.0")

    def on_think_click(self, event: Any) -> None:
        self.deselect_all()
        self.auto_bottom = False
        self.clear_scroll_anchor()

        try:
            autoscroll.stop(tab_id=self.tab_id)
        except Exception:
            pass

        current_line = int(self.index("current").split(".")[0])
        lines = self.get("1.0", "end - 1c").split("\n")
        target_line = None

        for i in range(current_line, len(lines)):
            if Output.marker_response in lines[i]:
                target_line = i + 1
                break

        if target_line:
            self.yview(f"{target_line}.0")

    def bind_hover(self, tag: str) -> None:
        self.tag_bind(tag, "<Enter>", lambda e, t=tag: self.on_highlight_enter(e, t))  # type: ignore
        self.tag_bind(tag, "<Leave>", self.on_highlight_leave)
        self.tag_bind(tag, "<Motion>", lambda e, t=tag: self.on_highlight_motion(e, t))  # type: ignore

    def on_highlight_leave(self, event: Any) -> None:
        self.tag_remove("highlight_hover", "1.0", "end")
        self.tag_remove("hover_underline", "1.0", "end")

    def on_highlight_enter(self, event: Any, tag: str) -> None:
        index = self.index(f"@{event.x},{event.y}")
        prev_idx = self.tag_prevrange(tag, f"{index}+1c")

        if (
            prev_idx
            and self.compare(prev_idx[0], "<=", index)
            and self.compare(index, "<=", prev_idx[1])
        ):
            sel_ranges = self.tag_ranges("sel")
            has_overlap = False

            for i in range(0, len(sel_ranges), 2):
                sel_start = sel_ranges[i]
                sel_end = sel_ranges[i + 1]

                if self.compare(sel_start, "<", prev_idx[1]) and self.compare(
                    sel_end, ">", prev_idx[0]
                ):
                    has_overlap = True
                    break

            if has_overlap:
                self.tag_add("hover_underline", prev_idx[0], prev_idx[1])
            else:
                self.tag_add("highlight_hover", prev_idx[0], prev_idx[1])

    def on_highlight_motion(self, event: Any, tag: str) -> None:
        self.tag_remove("highlight_hover", "1.0", "end")
        self.tag_remove("hover_underline", "1.0", "end")
        self.on_highlight_enter(event, tag)

    def bind_name_hover(self, tag: str) -> None:
        self.tag_bind(tag, "<Enter>", lambda e, t=tag: self.on_name_enter(e, t))  # type: ignore
        self.tag_bind(tag, "<Leave>", lambda e, t=tag: self.on_name_leave(e, t))  # type: ignore
        self.tag_bind(tag, "<Motion>", lambda e, t=tag: self.on_name_motion(e, t))  # type: ignore

    def on_name_leave(self, event: Any, tag: str) -> None:
        self.tag_remove(f"{tag}_hover", "1.0", "end")
        self.tag_remove("hover_underline", "1.0", "end")

    def on_name_enter(self, event: Any, tag: str) -> None:
        index = self.index(f"@{event.x},{event.y}")
        prev_idx = self.tag_prevrange(tag, f"{index}+1c")

        if (
            prev_idx
            and self.compare(prev_idx[0], "<=", index)
            and self.compare(index, "<=", prev_idx[1])
        ):
            sel_ranges = self.tag_ranges("sel")
            has_overlap = False

            for i in range(0, len(sel_ranges), 2):
                sel_start = sel_ranges[i]
                sel_end = sel_ranges[i + 1]

                if self.compare(sel_start, "<", prev_idx[1]) and self.compare(
                    sel_end, ">", prev_idx[0]
                ):
                    has_overlap = True
                    break

            if has_overlap:
                self.tag_add("hover_underline", prev_idx[0], prev_idx[1])
            else:
                self.tag_add(f"{tag}_hover", prev_idx[0], prev_idx[1])

    def on_name_motion(self, event: Any, tag: str) -> None:
        self.tag_remove(f"{tag}_hover", "1.0", "end")
        self.tag_remove("hover_underline", "1.0", "end")
        self.on_name_enter(event, tag)

    def check_text(self, text: str) -> str:
        if (args.max_text_insert > 0) and (len(text) > args.max_text_insert):
            text = (
                text[: args.max_text_insert]
                + f"\n\n[Truncated to {args.max_text_insert} characters]"
            )

        return text
