from __future__ import annotations

# Standard
import re
import tkinter as tk
from tkinter import ttk
import textwrap

# Modules
from .app import app
from .args import args
from .utils import utils
from .snippet import SnippetLabel, SnippetButton

class Table(tk.Frame):
    def __init__(self, parent: tk.Widget, content: str) -> None:
        super().__init__(parent, borderwidth=0, highlightthickness=0)
        self.parent = parent
        self.content = content
        self.header = tk.Frame(self)
        self.header.configure(background=app.theme.snippet_header_background)
        self.header_copy = SnippetButton(self.header, app.lang("menu_copy"))
        self.header_copy.bind("<Button-1>", lambda e: utils.copy(self.content))
        self.header_copy.pack(side=tk.RIGHT)
        self.header_view = SnippetLabel(self.header, app.lang("table_data"))
        self.header_view.pack(side=tk.LEFT)
        self.header.pack(side=tk.TOP, fill=tk.X)
        self.container = tk.Frame(self, cursor="xterm")
        self.container.configure(background=app.theme.snippet_background)
        self.canvas = tk.Canvas(self.container, highlightthickness=0, borderwidth=0, background=app.theme.snippet_background, cursor="xterm")
        self.scrollbar_y = ttk.Scrollbar(self.container, style="Normal.Vertical.TScrollbar", orient=tk.VERTICAL, command=self.canvas.yview, cursor="arrow")
        self.scrollbar_x = ttk.Scrollbar(self, style="Normal.Horizontal.TScrollbar", orient=tk.HORIZONTAL, command=self.canvas.xview, cursor="arrow")
        self.canvas.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)
        self.grid_frame = tk.Frame(self.canvas, background=app.theme.background_color, cursor="xterm")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        if args.scrollbars:
            self.scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.cells: list[tk.Text] = []
        self.update_content(content)
        self.setup_bindings()

    def setup_bindings(self) -> None:
        for widget in (self.canvas, self.grid_frame, self.container, self.header):
            widget.bind("<Enter>", lambda e: self.on_enter())
            widget.bind("<Leave>", lambda e: self.on_leave())
            widget.bind("<Button-4>", lambda e: self.scroll_up())
            widget.bind("<Button-5>", lambda e: self.scroll_down())
            widget.bind("<MouseWheel>", self.mouse_wheel)
            widget.bind("<Shift-Button-4>", lambda e: self.scroll_left())
            widget.bind("<Shift-Button-5>", lambda e: self.scroll_right())
            widget.bind("<Shift-MouseWheel>", self.mouse_wheel_x)
            widget.bind("<Button-1>", self.clear_selection)

    def on_enter(self) -> None:
        pass

    def on_leave(self) -> None:
        pass

    def overflowed(self) -> bool:
        pos = self.scrollbar_x.get()
        return pos[0] > 0.0 or pos[1] < 1.0

    def scroll_up(self) -> str:
        if args.tables_wheel_vertical:
            top, _ = self.canvas.yview()

            if top > 0.0:
                self.canvas.yview_scroll(-3, "units")
                return "break"

            self.parent.scroll_up(True)
        else:
            self.parent.scroll_up()
        return "break"

    def scroll_down(self) -> str:
        if args.tables_wheel_vertical:
            _, bottom = self.canvas.yview()

            if bottom < 1.0:
                self.canvas.yview_scroll(3, "units")
                return "break"

            self.parent.scroll_down(True)
        else:
            self.parent.scroll_down()
        return "break"

    def mouse_wheel(self, event: tk.Event) -> str:
        if args.tables_wheel_vertical:
            delta = int(-1 * (event.delta / 120))

            if delta < 0:
                top, _ = self.canvas.yview()

                if top > 0.0:
                    self.canvas.yview_scroll(delta, "units")
                    return "break"

                self.parent.scroll_up(True)
            else:
                _, bottom = self.canvas.yview()

                if bottom < 1.0:
                    self.canvas.yview_scroll(delta, "units")
                    return "break"

                self.parent.scroll_down(True)
        else:
            if event.delta > 0:
                self.parent.scroll_up()
            else:
                self.parent.scroll_down()
        return "break"

    def scroll_left(self) -> str:
        if not args.tables_wheel_horizontal or not self.overflowed():
            self.parent.tab_left()
            return "break"

        self.canvas.xview_scroll(-2, "units")
        return "break"

    def scroll_right(self) -> str:
        if not args.tables_wheel_horizontal or not self.overflowed():
            self.parent.tab_right()
            return "break"

        self.canvas.xview_scroll(2, "units")
        return "break"

    def mouse_wheel_x(self, event: tk.Event) -> str:
        if not args.tables_wheel_horizontal or not self.overflowed():
            if event.delta > 0:
                self.parent.tab_left()
            else:
                self.parent.tab_right()
            return "break"

        self.canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    def clear_selection(self, event: tk.Event | None = None) -> None:
        for t in self.cells:
            t.tag_remove("sel", "1.0", "end")

    def on_cell_click(self, event: tk.Event, widget: tk.Text) -> None:
        widget.focus_set()

        for t in self.cells:
            if t != widget:
                t.tag_remove("sel", "1.0", "end")

    def update_content(self, content: str) -> None:
        self.content = content

        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.cells = []

        raw_lines = content.strip().split("\n")
        rows: list[list[str]] = []
        is_separator_row = []

        for _, raw_row in enumerate(raw_lines):
            r = raw_row.strip()
            r = re.sub(r"^[|║│╔╠╚┌├└+]+", "", r)
            r = re.sub(r"[|║│╗╣╝┐┤┘+]+$", "", r)
            cols = [c.strip() for c in re.split(r"[|║│]", r)]
            is_sep = True

            for col in cols:
                if not col: continue

                if not re.match(r"^[ \t]*:?[\-═─]+:?[ \t]*$", col):
                    is_sep = False
                    break
            if all(not c for c in cols):
                is_sep = True

            is_separator_row.append(is_sep)
            rows.append(cols)

        num_cols = max((len(r) for r in rows), default=0)

        if num_cols == 0:
            return

        for row in rows:
            while len(row) < num_cols:
                row.append("")

        col_max_chars = [1] * num_cols

        for r_idx, row in enumerate(rows):
            if is_separator_row[r_idx]:
                continue

            for c_idx, cell in enumerate(row):
                col_max_chars[c_idx] = max(col_max_chars[c_idx], len(cell))

        max_col_chars = 150
        col_widths = [min(w, max_col_chars) for w in col_max_chars]
        row_count = 0

        for r_idx, row in enumerate(rows):
            if is_separator_row[r_idx]:
                continue

            is_header = (row_count == 0)

            bg_color = app.theme.snippet_header_background if is_header else (
                app.theme.snippet_background if row_count % 2 == 0 else app.theme.background_color
            )

            fg_color = app.theme.snippet_header_foreground if is_header else app.theme.snippet_foreground
            font = app.theme.get_output_font(True) if is_header else app.theme.get_snippet_font()

            for c_idx, cell in enumerate(row):
                w = col_widths[c_idx]
                lines = textwrap.wrap(cell, width=w, break_long_words=True) if cell else [""]
                h = max(1, len(lines))

                t = tk.Text(self.grid_frame, width=w, height=h, wrap="word",
                            background=bg_color, foreground=fg_color, font=font,
                            borderwidth=0, highlightthickness=0, padx=6, pady=4)

                t.insert("1.0", "\n".join(lines))
                t.configure(state="disabled")
                t.bind("<1>", lambda e, w=t: self.on_cell_click(e, w))
                t.bind("<Button-4>", lambda e: self.scroll_up())
                t.bind("<Button-5>", lambda e: self.scroll_down())
                t.bind("<MouseWheel>", self.mouse_wheel)
                t.bind("<Shift-Button-4>", lambda e: self.scroll_left())
                t.bind("<Shift-Button-5>", lambda e: self.scroll_right())
                t.bind("<Shift-MouseWheel>", self.mouse_wheel_x)
                t.grid(row=row_count, column=c_idx, padx=1, pady=1, sticky="nsew")
                self.grid_frame.grid_columnconfigure(c_idx, weight=w)
                self.cells.append(t)

            row_count += 1

        self.update_size()

    def update_size(self) -> None:
        try:
            width_pixels = self.parent.winfo_width() - self.parent.scrollbar.winfo_width()
            width_pixels = int(width_pixels * 0.98)

            if args.scrollbars:
                sb_width = self.scrollbar_y.winfo_width()

                if sb_width < 2:
                    sb_width = self.scrollbar_y.winfo_reqwidth()

                width_pixels -= sb_width

            self.container.pack_propagate(True)
            self.grid_frame.update_idletasks()
            req_height = self.grid_frame.winfo_reqheight()

            try:
                max_lines = args.snippets_max_lines
            except Exception:
                max_lines = 20

            max_h = max_lines * 26

            if req_height > max_h:
                req_height = max_h

            self.container.pack_propagate(False)
            self.container.configure(width=width_pixels, height=req_height)
            self.configure(width=width_pixels)

            if self.grid_frame.winfo_reqwidth() < width_pixels:
                self.canvas.itemconfig(self.canvas_window, width=width_pixels)
            else:
                self.canvas.itemconfig(self.canvas_window, width="")
        except tk.TclError:
            pass
