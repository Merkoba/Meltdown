from __future__ import annotations

# Standard
import re
import shlex
import tkinter as tk
from tkinter import ttk
from typing import Any, Literal

# Libraries
from pygments.lexers import get_lexer_by_name  # type: ignore
from pygments.styles import get_style_by_name  # type: ignore
from pygments.util import ClassNotFound  # type: ignore

# Modules
from .output import Output
from .args import args
from .app import app
from .utils import utils
from .gestures import Gestures
from .models import models
from .inputcontrol import inputcontrol
from .dialogs import Dialog, Commands
from .variables import variables
from .run import run
from .menus import Menu
from .formats import formats
from .datamanager import datamanager
from .wheel import wheel


class SnippetLabel(tk.Label):
    def __init__(self, parent: tk.Widget, text: str) -> None:
        super().__init__(parent, text=text)
        font = app.theme.get_output_font(True)
        fg_color = app.theme.snippet_header_foreground
        bg_color = app.theme.snippet_header_background

        self.configure(font=font)
        self.configure(cursor="arrow")
        self.pack(side=tk.LEFT, padx=5)
        self.configure(foreground=fg_color)
        self.configure(background=bg_color)

    def update_theme(self) -> None:
        font = app.theme.get_output_font(True)
        fg_color = app.theme.snippet_header_foreground
        bg_color = app.theme.snippet_header_background
        self.configure(font=font)
        self.configure(foreground=fg_color)
        self.configure(background=bg_color)

    def dim(self) -> None:
        self.configure(foreground="#777777")

    def undim(self) -> None:
        self.configure(foreground=app.theme.snippet_header_foreground)


class SnippetButton(tk.Label):
    def __init__(self, parent: tk.Widget, text: str, action_id: str = "") -> None:
        super().__init__(parent, text=text)
        self.action_id = action_id
        font = app.theme.get_output_font(True)
        fg_color = app.theme.snippet_header_foreground
        bg_color = app.theme.snippet_header_background
        self.configure(font=font)
        self.configure(cursor="hand2")
        self.pack(side=tk.RIGHT, padx=5)
        self.configure(foreground=fg_color)
        self.configure(background=bg_color)

        def on_enter(event: Any) -> None:
            self.configure(font=app.theme.get_output_font(True, True))

        def on_leave(event: Any) -> None:
            self.configure(font=app.theme.get_output_font(True))

        def on_click(event: Any) -> None:
            if self.action_id in ["bg"]:
                self.configure(
                    background=app.theme.highlight_background,
                    foreground=app.theme.highlight_foreground,
                )

                self.after(
                    150,
                    lambda: self.configure(
                        background=app.theme.snippet_header_background,
                        foreground=app.theme.snippet_header_foreground,
                    ),
                )

        self.bind("<Enter>", on_enter)
        self.bind("<Leave>", on_leave)
        self.bind("<Button-1>", on_click, add="+")

    def update_theme(self) -> None:
        font = app.theme.get_output_font(True)
        fg_color = app.theme.snippet_header_foreground
        bg_color = app.theme.snippet_header_background
        self.configure(font=font)
        self.configure(foreground=fg_color)
        self.configure(background=bg_color)

    def dim(self) -> None:
        self.configure(foreground="#777777")

    def undim(self) -> None:
        self.configure(foreground=app.theme.snippet_header_foreground)


class Snippet(tk.Frame):
    def __init__(self, parent: Output, content: str, language: str) -> None:
        super().__init__(parent, borderwidth=0, highlightthickness=0)
        self.content = utils.untab_text(content)
        self.language = language
        self.header = tk.Frame(self)
        self.header.configure(background=app.theme.snippet_header_background)
        self.wrap = (not language) or (language in ("Thoughts", "Prompt"))

        if language:
            if language == "Thoughts":
                header_text = app.lang("thoughts")
            elif language == "Prompt":
                header_text = app.lang("noun_prompt")
            else:
                header_text = language
        else:
            header_text = app.lang("noun_text")

        self.header_text = SnippetLabel(self.header, header_text)
        self.header_copy = SnippetButton(self.header, app.lang("menu_copy"), "bg")
        self.header_select = SnippetButton(self.header, app.lang("menu_select"))
        self.header_find = SnippetButton(self.header, app.lang("menu_find"))

        if args.snippet_button_explain:
            self.header_explain = SnippetButton(self.header, app.lang("menu_explain"))

        self.header_use = SnippetButton(self.header, app.lang("menu_use"))
        self.header_view = SnippetButton(self.header, app.lang("cmd_view"))

        if args.snippet_headers:
            self.header.pack(side=tk.TOP, fill=tk.X)

        self.text_container = tk.Frame(self)
        self.text_container.configure(background=app.theme.snippet_background)

        if self.wrap:
            wrap_mode: Literal["none", "char", "word"] = "word"
        else:
            wrap_mode = "none"

        self.text = tk.Text(self.text_container, wrap=wrap_mode, state="normal")
        self.text.configure(borderwidth=0, highlightthickness=0)
        self.text.delete("1.0", tk.END)

        def insert() -> None:
            self.text.insert("1.0", self.content)

        if language and args.syntax_highlighting:
            try:
                if not self.syntax_highlighter():
                    insert()
            except Exception as e:
                utils.error(e)
                insert()
        else:
            insert()

        self.text.configure(state="disabled")

        self.scrollbar_y = ttk.Scrollbar(
            self.text_container,
            style="Normal.Vertical.TScrollbar",
            orient=tk.VERTICAL,
        )

        self.scrollbar_y.configure(cursor="arrow")
        self.text.configure(yscrollcommand=self.scrollbar_y.set)
        self.scrollbar_y.configure(command=self.text.yview)

        self.scrollbar_x = ttk.Scrollbar(
            self, style="Normal.Horizontal.TScrollbar", orient=tk.HORIZONTAL
        )

        self.scrollbar_x.configure(cursor="arrow")
        self.text.configure(xscrollcommand=self.scrollbar_x.set)
        self.scrollbar_x.configure(command=self.text.xview)

        self.text.configure(
            selectbackground=app.theme.snippet_selection_background,
            selectforeground=app.theme.snippet_selection_foreground,
            inactiveselectbackground=app.theme.snippet_selection_background,
        )

        self.text.tag_configure(
            "sel",
            background=app.theme.snippet_selection_background,
            foreground=app.theme.snippet_selection_foreground,
        )

        self.scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.text_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        if args.scrollbars and (not self.wrap):
            self.scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.parent = parent
        num_lines = int(self.text.index("end - 1c").split(".")[0])

        if language == "Thoughts":
            self.max_lines = args.snippets_max_lines_thoughts
        elif language == "Prompt":
            self.max_lines = args.snippets_max_lines_prompt
        else:
            self.max_lines = args.snippets_max_lines

        self.text.configure(height=min(num_lines, self.max_lines))
        self.configure(background=app.theme.snippet_background)
        self.text.configure(background=app.theme.snippet_background)
        self.text.configure(foreground=app.theme.snippet_foreground)
        self.text.configure(font=app.theme.get_snippet_font())
        self.update_size()
        self.text.bind("<Map>", lambda e: self.update_size(), add="+")
        self.setup_bindings()

    def update_theme(self) -> None:
        if not self.winfo_exists():
            return

        self.configure(background=app.theme.snippet_background)
        self.header.configure(background=app.theme.snippet_header_background)
        self.text_container.configure(background=app.theme.snippet_background)
        self.text.configure(background=app.theme.snippet_background)
        self.text.configure(foreground=app.theme.snippet_foreground)
        self.text.configure(font=app.theme.get_snippet_font())

        self.text.configure(
            selectbackground=app.theme.snippet_selection_background,
            selectforeground=app.theme.snippet_selection_foreground,
            inactiveselectbackground=app.theme.snippet_selection_background,
        )

        self.text.tag_configure(
            "sel",
            background=app.theme.snippet_selection_background,
            foreground=app.theme.snippet_selection_foreground,
        )

        for child in self.header.winfo_children():
            if hasattr(child, "update_theme"):
                child.update_theme()  # pyright: ignore[reportAttributeAccessIssue]

        # Update syntax highlighting styles
        state = str(self.text.cget("state"))
        self.text.configure(state="normal")
        self.text.delete("1.0", tk.END)

        def insert() -> None:
            self.text.insert("1.0", self.content)

        if self.language and args.syntax_highlighting:
            try:
                if not self.syntax_highlighter():
                    insert()
            except Exception:
                insert()
        else:
            insert()

        self.text.configure(state=state)  # type: ignore[call-overload]

    def dim(self) -> None:
        if not self.winfo_exists():
            return

        try:
            self.text.tag_add("dim", "1.0", tk.END)
            self.text.tag_raise("dim")
            self.text.tag_configure("dim", foreground="#777777")
        except tk.TclError:
            return

        for child in self.header.winfo_children():
            dim_method = getattr(child, "dim", None)

            if callable(dim_method):
                dim_method()

    def undim(self) -> None:
        if not self.winfo_exists():
            return

        try:
            self.text.tag_remove("dim", "1.0", tk.END)
        except tk.TclError:
            return

        for child in self.header.winfo_children():
            undim_method = getattr(child, "undim", None)

            if callable(undim_method):
                undim_method()

    def update_size(self) -> None:
        if not self.winfo_exists():
            return

        if not self.text.winfo_ismapped():
            return

        try:
            char_width = self.text.tk.call(
                "font", "measure", self.text.cget("font"), "0"
            )
        except tk.TclError:
            return

        width_pixels = self.parent.winfo_width() - self.parent.scrollbar.winfo_width()
        width_pixels = int(width_pixels * 0.98)

        # Account for the new vertical scrollbar so lines don't overflow
        if args.scrollbars:
            sb_width = self.scrollbar_y.winfo_width()

            if sb_width < 2:
                sb_width = self.scrollbar_y.winfo_reqwidth()

            width_pixels -= sb_width

        if hasattr(self, "last_width") and (self.last_width == width_pixels):  # type: ignore
            return

        self.last_width = width_pixels
        width_chars = int(width_pixels / char_width)
        self.text.configure(width=width_chars)

        if self.wrap:
            self.text.update_idletasks()
            res = self.text.count("1.0", "end - 1c", "displaylines")
            num_lines = res[0] + 1 if res else 1
            self.text.configure(height=min(num_lines, self.max_lines))

    def overflowed(self) -> bool:
        """Returns True if the *horizontal* scrollbar is active."""
        pos = self.scrollbar_x.get()
        return pos[0] > 0.0 or pos[1] < 1.0

    def is_over_scrollbar(self, event: Any, scrollbar: ttk.Scrollbar) -> bool:
        if not event or not hasattr(event, "x_root") or not scrollbar.winfo_ismapped():
            return False

        x = event.x_root
        y = event.y_root
        sx = scrollbar.winfo_rootx()
        sy = scrollbar.winfo_rooty()
        sw = scrollbar.winfo_width()
        sh = scrollbar.winfo_height()
        pad = args.scrollbar_hover_area

        return bool(
            (sx - pad) <= x <= (sx + sw + pad) and (sy - pad) <= y <= (sy + sh + pad)
        )

    def scroll_up(self, event: Any = None) -> str:
        allow = args.snippets_wheel_vertical

        if self.is_over_scrollbar(event, self.scrollbar_y):
            allow = True

        if allow:
            top, _ = self.text.yview()

            if top > 0.0:
                self.text.yview_scroll(-args.snippets_wheel_vertical_amount, "units")
        else:
            self.parent.scroll_up()

        return "break"

    def scroll_down(self, event: Any = None) -> str:
        allow = args.snippets_wheel_vertical

        if self.is_over_scrollbar(event, self.scrollbar_y):
            allow = True

        if allow:
            _, bottom = self.text.yview()

            if bottom < 1.0:
                self.text.yview_scroll(args.snippets_wheel_vertical_amount, "units")
        else:
            self.parent.scroll_down()

        return "break"

    def bind_wheel(self, widget: tk.Widget | tk.Toplevel) -> None:
        """Wheel scrolls vertically, Shift scrolls horizontally, Control changes the font size."""
        wheel.bind(widget.bind, self.scroll_up, self.scroll_down)
        wheel.bind(widget.bind, self.scroll_left, self.scroll_right, "Shift")

        wheel.bind(
            widget.bind,
            lambda e: self.parent.increase_font(),
            lambda e: self.parent.decrease_font(),
            "Control",
        )

    def setup_bindings(self) -> None:
        def bind_scroll_events(widget: tk.Widget | tk.Toplevel) -> None:
            widget.bind("<Button-1>", lambda e: self.on_click(), add="+")
            self.bind_wheel(widget)

            for child in widget.winfo_children():
                bind_scroll_events(child)

        bind_scroll_events(self)
        self.header_copy.bind("<Button-1>", lambda e: self.copy_all(), add="+")

        if hasattr(self, "header_explain"):
            self.header_explain.bind("<Button-1>", lambda e: self.explain(), add="+")

        self.header_view.bind("<Button-1>", lambda e: self.view_text(), add="+")
        self.header_use.bind("<Button-1>", lambda e: self.use_menu(e), add="+")
        self.header_select.bind("<Button-1>", lambda e: self.select_all(), add="+")
        self.header_find.bind("<Button-1>", lambda e: self.find(), add="+")
        self.text.bind("<Motion>", lambda e: self.on_motion(e))
        self.text.bind("<Double-Button-1>", lambda e: self.on_double_click(e))
        self.text.bind("<Triple-Button-1>", lambda e: self.on_triple_click(e))
        self.text.bind("<Control-d>", lambda e: self.select_next())
        self.gestures = Gestures(self, self.text, self.on_right_click)

    def update_font(self) -> None:
        font_header = app.theme.get_output_font(True)
        snippet_font = app.theme.get_snippet_font()
        self.text.configure(font=snippet_font)

        for child in self.header.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(font=font_header)

        self.last_width = -1
        self.update_size()

    def scroll_left(self, event: Any = None) -> str:
        allow = args.snippets_wheel_horizontal

        if self.is_over_scrollbar(event, self.scrollbar_x):
            allow = True

        if not allow:
            self.parent.tab_left()
            return "break"

        if not self.overflowed():
            self.parent.tab_left()
            return "break"

        self.text.xview_scroll(-args.snippets_wheel_horizontal_amount, "units")
        return "break"

    def scroll_right(self, event: Any = None) -> str:
        allow = args.snippets_wheel_horizontal

        if self.is_over_scrollbar(event, self.scrollbar_x):
            allow = True

        if not allow:
            self.parent.tab_right()
            return "break"

        if not self.overflowed():
            self.parent.tab_right()
            return "break"

        self.text.xview_scroll(args.snippets_wheel_horizontal_amount, "units")
        return "break"

    def copy_all(self) -> None:
        app.hide_all()
        self.deselect_all()
        utils.copy(self.content)

    def select_all(self) -> None:
        app.hide_all()
        self.text.tag_add("sel", "1.0", tk.END)

    def deselect_all(self) -> None:
        if not self.text:
            return

        self.text.tag_remove("sel", "1.0", tk.END)

    def get_sample(self) -> str:
        sample = self.content[0 : args.explain_sample]
        return sample.replace("\n", " ").strip()

    def explain(self) -> None:
        if args.confirm_explain:
            Dialog.show_confirm(app.lang("explain_this"), lambda: self.do_explain())
        else:
            self.do_explain()

    def do_explain(self) -> None:
        sample = self.get_sample()
        text = f"Explain this snippet: {sample}"
        models.prompt(text, self.parent.tab_id)

    def run_shell(self) -> None:
        if args.confirm_run_shell:
            Dialog.show_confirm(app.lang("run_shell"), lambda: self.do_run_shell())
        else:
            self.do_run_shell()

    def do_run_shell(self) -> None:
        text = self.get_text()
        run.run_shell(text)

    def run_python(self) -> None:
        if args.confirm_run_python:
            Dialog.show_confirm(app.lang("run_python"), lambda: self.do_run_python())
        else:
            self.do_run_python()

    def do_run_python(self) -> None:
        text = self.get_text()
        run.run_python(text)

    def use_variable(self) -> None:
        sample = self.get_sample()
        variables.do_set_variable("snippet", sample, feedback=False)
        v = variables.varname("snippet")
        inputcontrol.clean_insert(v)

    def on_motion(self, event: Any) -> None:
        current_index = self.text.index(tk.CURRENT)

        Output.words = self.text.get(
            f"{current_index} wordstart", f"{current_index} wordend"
        )

    def get_text(self) -> str:
        return self.text.get("1.0", tk.END).strip()

    def get_selected_text(self) -> str:
        try:
            ranges = self.text.tag_ranges(tk.SEL)

            if not ranges:
                return ""

            texts = [
                self.text.get(ranges[i], ranges[i + 1])
                for i in range(0, len(ranges), 2)
            ]

            return "\n".join(texts)
        except tk.TclError:
            return ""

    def select_next(self, event: Any = None) -> str:
        try:
            ranges = self.text.tag_ranges("sel")

            if not ranges:
                return ""

            if len(ranges) == 2:
                self.initial_sel = (str(ranges[0]), str(ranges[1]))
                self.last_search_pos = str(ranges[1])

            if getattr(self, "initial_sel", None) is None:
                self.initial_sel = (str(ranges[0]), str(ranges[1]))

            if getattr(self, "last_search_pos", None) is None:
                self.last_search_pos = str(ranges[-1])

            text_to_search = self.text.get(self.initial_sel[0], self.initial_sel[1])

            def find_next_unselected(start_pos: str, stop_pos: str) -> str | None:
                curr = start_pos

                while True:
                    match_pos = self.text.search(
                        text_to_search, curr, stopindex=stop_pos, nocase=False
                    )

                    if not match_pos:
                        return None

                    if "sel" not in self.text.tag_names(match_pos):
                        return match_pos

                    curr = f"{match_pos}+{len(text_to_search)}c"

            pos = find_next_unselected(self.last_search_pos, tk.END)

            if not pos:
                pos = find_next_unselected("1.0", self.initial_sel[0])

            if pos:
                end_pos = f"{pos}+{len(text_to_search)}c"
                self.text.tag_add("sel", pos, end_pos)
                self.text.see(pos)
                self.last_search_pos = end_pos
            else:
                self.text.see(self.initial_sel[0])

            return "break"
        except tk.TclError:
            return ""

    def syntax_highlighter(self) -> bool:
        try:
            lexer = get_lexer_by_name(self.language, stripall=True)
        except ClassNotFound:
            return False

        style = get_style_by_name(app.theme.syntax_style)
        parsed = style.list_styles()

        for key in parsed:
            if key[1]["color"] != "" and key[1]["color"] is not None:
                color = "#" + key[1]["color"]
                key_ = str(key[0])
                self.text.tag_configure(key_, foreground=color)
                self.text.tag_lower(key_)

        tokens = list(lexer.get_tokens(self.content))
        insert_args = []

        for text in tokens:
            insert_args.append(text[1])
            insert_args.append(str(text[0]))

            if len(insert_args) >= 10000:
                self.text.insert(tk.END, *insert_args)
                insert_args.clear()

        if insert_args:
            self.text.insert(tk.END, *insert_args)

        last_line_index = self.text.index("end - 1c linestart")
        last_line_text = self.text.get(last_line_index, "end - 1c")

        if not last_line_text.strip():
            self.text.delete(last_line_index, "end")

        return True

    def on_click(self) -> None:
        app.hide_all()
        self.parent.deselect_all()
        self.parent.display.unpick()

    def on_double_click(self, event: Any) -> str:
        index = self.text.index(f"@{event.x},{event.y}")
        line_num = index.split(".")[0]
        tk_col = int(index.split(".")[1])
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")

        def to_tk_col(py_col: int) -> int:
            return py_col + sum(1 for c in line_text[:py_col] if ord(c) > 0xFFFF)

        def from_tk_col(tk_c: int) -> int:
            py_col = 0
            curr_tk = 0

            for c in line_text:
                if curr_tk >= tk_c:
                    break

                curr_tk += 2 if ord(c) > 0xFFFF else 1
                py_col += 1

            return py_col

        py_col = from_tk_col(tk_col)

        for match in re.finditer(r"\w+|[^\w\s]+", line_text):
            if match.start() <= py_col <= match.end():
                tk_start = to_tk_col(match.start())
                tk_end = to_tk_col(match.end())
                self.deselect_all()

                self.text.tag_add(
                    "sel", f"{line_num}.{tk_start}", f"{line_num}.{tk_end}"
                )

                self.text.mark_set("sel_anchor", f"{line_num}.{tk_start}")
                return "break"

        return "break"

    def on_triple_click(self, event: Any) -> str:
        index = self.text.index(f"@{event.x},{event.y}")
        line_num = index.split(".")[0]
        self.deselect_all()
        self.text.tag_add("sel", f"{line_num}.0", f"{line_num}.end")
        self.text.mark_set("sel_anchor", f"{line_num}.0")
        return "break"

    def find(self) -> None:
        from .findmanager import findmanager

        app.hide_all()
        findmanager.find(tab_id=self.parent.tab_id, widget=self.text)

    def on_right_click(self, event: Any) -> None:
        self.parent.on_right_click(event, self.text)

    def view_text(self) -> None:
        text = self.content.strip()
        text = utils.remove_multiple_lines(text)
        cmds = Commands()
        cmds.add(app.lang("cmd_markdown"), lambda a: formats.view_markdown_text(text))
        Dialog.show_msgbox(app.lang("raw_text"), text, commands=cmds)

    def use_menu(self, event: Any) -> None:
        menu = Menu()
        menu.add("Var", lambda a: self.use_variable())
        menu.add("Shell", lambda a: self.run_shell())
        menu.add("Python", lambda a: self.run_python())
        menu.add("Pipe", lambda a: self.pipe())
        menu.show(event)

    def pipe(self) -> None:
        data = self.content

        if not data:
            return

        def ok_action(entry_text: str) -> None:
            if not entry_text:
                return

            data_m = datamanager.get()
            data_m["last_pipe_cmd_snippet"] = entry_text
            datamanager.save(data_m)
            path = app.save_temp_file(data, "txt")
            safe_path = shlex.quote(str(path))
            user_shell = utils.get_shell()
            parsed_cmd = entry_text

            types = [
                "{data}",
            ]

            for tp in types:
                if tp in parsed_cmd:
                    parsed_cmd = parsed_cmd.replace(tp, safe_path)

            if parsed_cmd != entry_text:
                cmd = f"{parsed_cmd}; echo; read -p 'Press Enter to close...'"
            else:
                cmd = f"cat {safe_path} | {entry_text}; echo; read -p 'Press Enter to close...'"

            term_cmd = utils.get_terminal()

            if term_cmd in ["gnome-terminal", "kitty"]:
                app.run_command([term_cmd, "--", user_shell, "-c", cmd])
            else:
                app.run_command([term_cmd, "-e", user_shell, "-c", cmd])

        data_m = datamanager.get()
        last_pipe = data_m.get("last_pipe_cmd_snippet", "")
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_pipe_info())

        Dialog.show_input(
            app.lang("btn_run_cmd"), ok_action, commands=cmds, value=last_pipe
        )

    def show_pipe_info(self) -> None:
        msg = """Use this to pipe data to programs.
You can use the {{data}} placeholder.""".format()

        Dialog.show_msgbox(app.lang("title_information"), msg)
