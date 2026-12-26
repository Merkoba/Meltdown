from __future__ import annotations

# Standard
import re
import json
import shlex
import textwrap
import tkinter as tk
from typing import Any
from tkinter import ttk
from tkinter import font as tkfont

# Modules
from .app import app
from .args import args
from .utils import utils
from .dialogs import Dialog, Commands
from .snippet import SnippetLabel, SnippetButton
from .gestures import Gestures
from .datamanager import datamanager
from .wheel import wheel


class Table(tk.Frame):
    # X can't handle a window bigger than 32767 pixels on either side. A grid
    # past that (about 1200 one-line rows) doesn't fail with an error that can
    # be caught, it kills the whole app. Bigger tables are drawn up to these
    # limits, the copy buttons still give all of the data.
    max_grid_height = 30_000
    max_columns = 100

    def __init__(self, parent: Any, content: str) -> None:
        super().__init__(parent, borderwidth=0, highlightthickness=0)
        self.parent = parent
        self.last_width: int = -1
        self.sort_col: int = -1
        self.sort_reverse: bool = False
        self.content = content
        self.header = tk.Frame(self, cursor="arrow")
        self.header.configure(background=app.theme.snippet_header_background)

        self.header_copy_text = SnippetButton(
            self.header, app.lang("menu_copy_text"), "bg"
        )

        self.header_copy_text.bind(
            "<Button-1>", lambda e: utils.copy(self.content), add="+"
        )

        self.header_copy_text.pack(side=tk.RIGHT)

        self.header_copy_tsv = SnippetButton(
            self.header, app.lang("menu_copy_tsv"), "bg"
        )

        self.header_copy_tsv.bind("<Button-1>", lambda e: self.copy_tsv(), add="+")
        self.header_copy_tsv.pack(side=tk.RIGHT)

        self.header_copy_json = SnippetButton(
            self.header, app.lang("menu_copy_json"), "bg"
        )

        self.header_copy_json.bind("<Button-1>", lambda e: self.copy_json(), add="+")
        self.header_copy_json.pack(side=tk.RIGHT)
        self.header_pipe = SnippetButton(self.header, "Pipe")
        self.header_pipe.bind("<Button-1>", lambda e: self.pipe(), add="+")
        self.header_pipe.pack(side=tk.RIGHT)
        self.header_view = SnippetLabel(self.header, app.lang("table_data"))
        self.header_view.pack(side=tk.LEFT)

        if args.table_headers:
            self.header.pack(side=tk.TOP, fill=tk.X)

        self.container = tk.Frame(self, cursor="arrow")
        self.container.configure(background=app.theme.snippet_background)

        self.canvas = tk.Canvas(
            self.container,
            highlightthickness=0,
            borderwidth=0,
            background=app.theme.snippet_background,
            cursor="arrow",
        )

        self.scrollbar_y = ttk.Scrollbar(
            self.container,
            style="Snippet.Vertical.TScrollbar",
            orient=tk.VERTICAL,
            command=self.canvas.yview,
            cursor="arrow",
        )

        self.scrollbar_x = ttk.Scrollbar(
            self,
            style="Snippet.Horizontal.TScrollbar",
            orient=tk.HORIZONTAL,
            command=self.canvas.xview,
            cursor="arrow",
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set
        )

        self.grid_frame = tk.Frame(
            self.canvas, background=app.theme.background_color, cursor="arrow"
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.grid_frame, anchor="nw"
        )

        self.grid_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        if args.scrollbars:
            self.scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.cells: list[tk.Text] = []
        self.shown_rows = 0
        self.drawn_rows: list[list[str]] = []
        self.cut_notice: tk.Label | None = None
        self.update_content(content)
        self.setup_bindings()

    def update_theme(self) -> None:
        self.header.configure(background=app.theme.snippet_header_background)
        self.container.configure(background=app.theme.snippet_background)
        self.canvas.configure(background=app.theme.snippet_background)
        self.grid_frame.configure(background=app.theme.background_color)

        for widget in self.header.winfo_children():
            update_theme_method = getattr(widget, "update_theme", None)

            if callable(update_theme_method):
                update_theme_method()

        if hasattr(self, "parsed_rows"):
            cell_idx = 0
            row_count = 0

            for r_idx, row in enumerate(self.parsed_rows):
                if getattr(self, "is_separator_row", [])[r_idx]:
                    continue

                is_header = row_count == 0

                bg_color = (
                    app.theme.snippet_header_background
                    if is_header
                    else (
                        app.theme.snippet_background
                        if row_count % 2 == 0
                        else app.theme.background_color
                    )
                )

                fg_color = (
                    app.theme.snippet_header_foreground
                    if is_header
                    else app.theme.snippet_foreground
                )

                font = (
                    app.theme.get_output_font(True)
                    if is_header
                    else app.theme.get_snippet_font()
                )

                for _ in row:
                    if cell_idx < len(self.cells):
                        t = self.cells[cell_idx]
                        t.configure(background=bg_color, foreground=fg_color, font=font)

                    cell_idx += 1

                row_count += 1

    def update_font(self) -> None:
        self.update_theme()
        self.last_width = -1
        self.update_size()

    def dim(self) -> None:
        for child in self.header.winfo_children():
            dim_method = getattr(child, "dim", None)

            if callable(dim_method):
                dim_method()

        for cell in self.cells:
            cell.configure(foreground="#777777")

    def undim(self) -> None:
        self.update_theme()

    def setup_bindings(self) -> None:
        scroll_widgets = (
            self.canvas,
            self.grid_frame,
            self.container,
            self.header,
            self.scrollbar_y,
            self.scrollbar_x,
            *self.header.winfo_children(),
        )

        for widget in scroll_widgets:
            self.bind_wheel(widget)

            if widget in (self.canvas, self.grid_frame, self.container, self.header):
                widget.bind("<Enter>", lambda e: self.on_enter())
                widget.bind("<Leave>", lambda e: self.on_leave())
                widget.bind("<Button-1>", self.clear_selection)

        self.gestures = Gestures(self, None, self.on_right_click)

    def on_right_click(self, event: tk.Event) -> None:
        if isinstance(event.widget, tk.Text):
            self.parent.on_right_click(event, event.widget)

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

    def on_enter(self) -> None:
        pass

    def on_leave(self) -> None:
        pass

    def overflowed(self) -> bool:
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
        allow = args.tables_wheel_vertical

        if self.is_over_scrollbar(event, self.scrollbar_y):
            allow = True

        if allow:
            top, _ = self.canvas.yview()

            if top > 0.0:
                self.canvas.yview_scroll(-args.tables_wheel_vertical_amount, "units")
        else:
            self.parent.scroll_up()

        return "break"

    def scroll_down(self, event: Any = None) -> str:
        allow = args.tables_wheel_vertical

        if self.is_over_scrollbar(event, self.scrollbar_y):
            allow = True

        if allow:
            _, bottom = self.canvas.yview()

            if bottom < 1.0:
                self.canvas.yview_scroll(args.tables_wheel_vertical_amount, "units")
        else:
            self.parent.scroll_down()

        return "break"

    def scroll_left(self, event: Any = None) -> str:
        allow = args.tables_wheel_horizontal

        if self.is_over_scrollbar(event, self.scrollbar_x):
            allow = True

        if not allow or not self.overflowed():
            self.parent.tab_left()
            return "break"

        self.canvas.xview_scroll(-args.tables_wheel_horizontal_amount, "units")
        return "break"

    def scroll_right(self, event: Any = None) -> str:
        allow = getattr(args, "tables_wheel_horizontal", False)

        if self.is_over_scrollbar(event, self.scrollbar_x):
            allow = True

        if not allow or not self.overflowed():
            self.parent.tab_right()
            return "break"

        self.canvas.xview_scroll(args.tables_wheel_horizontal_amount, "units")
        return "break"

    def clear_selection(self, event: tk.Event | None = None) -> None:
        for t in self.cells:
            t.tag_remove("sel", "1.0", "end")

    def get_selected_text(self) -> str:
        if not hasattr(self, "cells"):
            return ""

        try:
            for t in self.cells:
                ranges = t.tag_ranges(tk.SEL)

                if ranges:
                    texts = [
                        t.get(ranges[i], ranges[i + 1])
                        for i in range(0, len(ranges), 2)
                    ]

                    return "\n".join(texts)
        except tk.TclError:
            pass

        return ""

    def on_cell_click(self, event: tk.Event, widget: tk.Text) -> None:
        widget.focus_set()

        for t in self.cells:
            if t != widget:
                t.tag_remove("sel", "1.0", "end")

    def sort_by_col(self, col_idx: int) -> None:
        if getattr(self, "sort_col", -1) == col_idx:
            self.sort_reverse = not getattr(self, "sort_reverse", False)
        else:
            self.sort_col = col_idx
            self.sort_reverse = False

        self.update_content(self.content, fast_sort=True)

    def fitting_rows(self, widths: list[int] | None = None) -> int:
        """How many of the parsed rows can be drawn before the grid gets too
        tall. Without column widths every row is counted as a single line."""
        linespace = 30

        try:
            for font in (app.theme.get_snippet_font(), app.theme.get_output_font(True)):
                metric = int(tkfont.Font(font=font).metrics("linespace"))
                linespace = max(linespace, metric)
        except (tk.TclError, ValueError):
            pass

        total = 0

        for r_idx, row in enumerate(self.parsed_rows):
            if self.is_separator_row[r_idx]:
                continue

            lines = 1

            if widths:
                for cell, width in zip(row, widths, strict=False):
                    if len(cell) > width:
                        wrapped = textwrap.wrap(
                            cell, width=width, break_long_words=True
                        )

                        lines = max(lines, len(wrapped))

            # Each cell has 4 pixels of padding and 1 of spacing on both sides
            total += (lines * linespace) + 10

            if total > self.max_grid_height:
                return r_idx

        return len(self.parsed_rows)

    def is_cut(self) -> bool:
        """True when part of the table is not drawn."""
        if self.shown_rows < len(self.parsed_rows):
            return True

        return any(len(row) > self.max_columns for row in self.parsed_rows)

    def show_cut_notice(self) -> None:
        """Tell the user, under the grid, that the table is not shown in full."""
        if self.cut_notice:
            self.cut_notice.destroy()
            self.cut_notice = None

        if not self.is_cut():
            return

        self.cut_notice = tk.Label(
            self.grid_frame,
            text=app.lang("table_cut"),
            anchor="w",
            padx=6,
            pady=4,
            font=app.theme.get_snippet_font(),
            background=app.theme.snippet_header_background,
            foreground=app.theme.snippet_header_foreground,
        )

        self.cut_notice.grid(
            row=len(self.parsed_rows) + 1,
            column=0,
            columnspan=max(1, getattr(self, "last_num_cols", 1)),
            sticky="nsew",
        )

        self.bind_wheel(self.cut_notice)

    def trim_rows(self, limit: int) -> None:
        """Remove the cells of the rows from this one on, when they were drawn."""
        if limit >= self.shown_rows:
            return

        data_rows = sum(1 for is_sep in self.is_separator_row[:limit] if not is_sep)
        keep = data_rows * getattr(self, "last_num_cols", 0)

        for cell in self.cells[keep:]:
            cell.destroy()

        self.cells = self.cells[:keep]
        self.shown_rows = limit
        self.show_cut_notice()

    def update_content(self, content: str, fast_sort: bool = False) -> None:
        from .output import Output

        self.content = content
        raw_lines = content.strip().split("\n")
        filtered_lines = []

        for raw_line in raw_lines:
            clean_line = raw_line

            if Output.marker_prompt_end in clean_line:
                idx = clean_line.rfind(Output.marker_prompt_end)
                clean_line = clean_line[idx + len(Output.marker_prompt_end) :]

            clean_line = clean_line.strip()

            if not clean_line:
                continue

            # Discard line if it's purely a stray marker without table content
            is_stray_marker = False

            for marker in (Output.marker_user, Output.marker_ai, Output.marker_space):
                if clean_line.startswith(marker) and "|" not in clean_line:
                    is_stray_marker = True
                    break

            if is_stray_marker:
                continue

            filtered_lines.append(clean_line)

        raw_lines = filtered_lines
        rows: list[list[str]] = []
        is_separator_row = []

        for _, raw_row in enumerate(raw_lines):
            r = raw_row.strip()
            r = re.sub(r"^\|", "", r)
            r = re.sub(r"\|$", "", r)

            cols = []
            current_col = []
            in_code = False
            escape = False

            for char in r:
                if escape:
                    current_col.append(char)
                    escape = False
                elif char == "\\":
                    current_col.append(char)
                    escape = True
                elif char == "`":
                    in_code = not in_code
                    current_col.append(char)
                elif char == "|" and not in_code:
                    cols.append("".join(current_col).strip())
                    current_col = []
                else:
                    current_col.append(char)

            cols.append("".join(current_col).strip())
            is_sep = True

            for col in cols:
                if not col:
                    continue

                if not re.match(r"^[ \t]*:?-+:?[ \t]*$", col):
                    is_sep = False
                    break
            if all(not c for c in cols):
                is_sep = True

            is_separator_row.append(is_sep)
            rows.append(cols)

        self.parsed_rows = rows
        self.is_separator_row = is_separator_row

        if getattr(self, "sort_col", -1) >= 0:
            data_rows = []
            passed_first_header = False

            for r_idx, row in enumerate(rows):
                if is_separator_row[r_idx]:
                    passed_first_header = True
                    continue

                if not passed_first_header:
                    continue

                data_rows.append(row)

            if data_rows:

                def sort_key(row: list[str]) -> tuple[int, Any]:
                    val = row[self.sort_col] if self.sort_col < len(row) else ""

                    try:
                        return (0, float(val))
                    except ValueError:
                        return (
                            1,
                            [
                                int(c) if c.isdigit() else c.lower()
                                for c in re.split(r"(\d+)", val)
                            ],
                        )

                sorted_data = sorted(
                    data_rows,
                    key=sort_key,
                    reverse=getattr(self, "sort_reverse", False),
                )

                new_rows = []
                data_idx = 0
                passed_first_header_2 = False

                for r_idx, row in enumerate(rows):
                    if is_separator_row[r_idx]:
                        passed_first_header_2 = True
                        new_rows.append(row)
                        continue

                    if not passed_first_header_2:
                        new_rows.append(row)
                        continue

                    new_rows.append(sorted_data[data_idx])
                    data_idx += 1

                rows = new_rows
                self.parsed_rows = rows

        num_cols = max((len(r) for r in rows), default=0)

        if num_cols == 0:
            for widget in self.grid_frame.winfo_children():
                widget.destroy()

            self.cells = []
            self.cut_notice = None
            self.last_num_cols = 0
            return

        for row in rows:
            while len(row) < num_cols:
                row.append("")

        # Only draw what fits, see max_grid_height
        num_cols = min(num_cols, self.max_columns)
        shown = self.fitting_rows()

        if shown < len(rows):
            drawn = [row[:num_cols] for row in rows[:shown]]
            same_cols = getattr(self, "last_num_cols", 0) == num_cols

            # Rows past the cut change nothing on screen. Without this, every
            # row a model adds to an oversized table rebuilds all of it.
            if same_cols and (drawn == self.drawn_rows):
                return

            self.drawn_rows = drawn
        else:
            self.drawn_rows = []

        col_max_chars = [1] * num_cols

        for r_idx, row in enumerate(rows[:shown]):
            if is_separator_row[r_idx]:
                continue

            for c_idx, cell in enumerate(row[:num_cols]):
                col_max_chars[c_idx] = max(col_max_chars[c_idx], len(cell))

        self.col_max_chars = col_max_chars
        col_widths = col_max_chars

        expected_cells_count = (
            sum(1 for r_idx in range(shown) if not is_separator_row[r_idx]) * num_cols
        )

        if (
            hasattr(self, "cells")
            and len(self.cells) == expected_cells_count
            and getattr(self, "last_num_cols", 0) == num_cols
        ):
            if fast_sort:
                cell_idx = 0
                row_count = 0

                for r_idx, row in enumerate(rows[:shown]):
                    if is_separator_row[r_idx]:
                        continue

                    is_header = row_count == 0

                    for _c_idx, cell in enumerate(row[:num_cols]):
                        if not is_header:
                            t = self.cells[cell_idx]
                            w = int(t.cget("width"))

                            lines = (
                                textwrap.wrap(cell, width=w, break_long_words=True)
                                if cell
                                else [""]
                            )

                            h = max(1, len(lines))
                            t.configure(state="normal")
                            t.delete("1.0", "end")
                            t.insert("1.0", "\n".join(lines))
                            t.configure(height=h, state="disabled")
                        cell_idx += 1

                    row_count += 1
                return

            self.last_width = -1
            self.update_size()
            return

        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.cells = []
        self.cut_notice = None
        self.last_num_cols = num_cols
        self.shown_rows = shown
        row_count = 0

        for r_idx, row in enumerate(rows[:shown]):
            if is_separator_row[r_idx]:
                continue

            is_header = row_count == 0

            bg_color = (
                app.theme.snippet_header_background
                if is_header
                else (
                    app.theme.snippet_background
                    if row_count % 2 == 0
                    else app.theme.background_color
                )
            )

            fg_color = (
                app.theme.snippet_header_foreground
                if is_header
                else app.theme.snippet_foreground
            )

            font = (
                app.theme.get_output_font(True)
                if is_header
                else app.theme.get_snippet_font()
            )

            for c_idx, cell in enumerate(row[:num_cols]):
                w = col_widths[c_idx]

                lines = (
                    textwrap.wrap(cell, width=w, break_long_words=True)
                    if cell
                    else [""]
                )

                h = max(1, len(lines))

                t = tk.Text(
                    self.grid_frame,
                    width=w,
                    height=h,
                    wrap="word",
                    background=bg_color,
                    foreground=fg_color,
                    font=font,
                    borderwidth=0,
                    highlightthickness=0,
                    padx=6,
                    pady=4,
                    cursor="hand2" if is_header else "xterm",
                )

                t.insert("1.0", "\n".join(lines))
                t.configure(state="disabled")

                if is_header:
                    t.bind(
                        "<1>",
                        lambda e, col=c_idx: (self.sort_by_col(col), "break")[1],  # type: ignore
                    )

                    t.bind(
                        "<Double-Button-1>",
                        lambda e, col=c_idx: (self.sort_by_col(col), "break")[1],  # type: ignore
                    )

                    t.bind(
                        "<Triple-Button-1>",
                        lambda e, col=c_idx: (self.sort_by_col(col), "break")[1],  # type: ignore
                    )

                    t.bind("<B1-Motion>", lambda e: "break")
                    t.bind("<Shift-Button-1>", lambda e: "break")
                else:
                    t.bind("<1>", lambda e, w=t: self.on_cell_click(e, w))  # type: ignore

                self.bind_wheel(t)
                t.grid(row=row_count, column=c_idx, padx=1, pady=1, sticky="nsew")
                self.grid_frame.grid_columnconfigure(c_idx, weight=w)
                self.cells.append(t)

                if hasattr(self, "gestures"):
                    self.gestures.bind(t)

            row_count += 1

        self.show_cut_notice()
        self.last_width = -1
        self.update_size()

    def update_size(self) -> None:
        try:
            width_pixels = (
                self.parent.winfo_width() - self.parent.scrollbar.winfo_width()
            )

            width_pixels = int(width_pixels * 0.98)
            canvas_width = width_pixels

            if args.scrollbars:
                sb_width = self.scrollbar_y.winfo_width()

                if sb_width < 2:
                    sb_width = self.scrollbar_y.winfo_reqwidth()

                canvas_width -= sb_width

            if self.last_width == width_pixels:
                return

            self.last_width = width_pixels

            try:
                sample_cell = None

                for t in self.cells:
                    if t.cget("cursor") != "arrow":
                        sample_cell = t
                        break

                if not sample_cell and self.cells:
                    sample_cell = self.cells[0]

                if sample_cell:
                    char_width = sample_cell.tk.call(
                        "font", "measure", sample_cell.cget("font"), "0"
                    )
                else:
                    char_width = 10
            except tk.TclError:
                char_width = 10

            total_cols = getattr(self, "last_num_cols", 1)

            if total_cols == 0:
                total_cols = 1

            available_chars = max(
                10, int((canvas_width - (16 * total_cols) - 30) / char_width)
            )

            if hasattr(self, "col_max_chars"):
                new_col_widths = [0] * total_cols
                remaining_chars = available_chars
                remaining_cols = list(range(total_cols))

                sorted_cols = sorted(
                    remaining_cols, key=lambda i: self.col_max_chars[i]
                )

                for idx, c_idx in enumerate(sorted_cols):
                    fair_share = remaining_chars // max(1, (len(sorted_cols) - idx))
                    w = self.col_max_chars[c_idx]

                    if w <= fair_share:
                        new_col_widths[c_idx] = w
                        remaining_chars -= w
                    else:
                        new_col_widths[c_idx] = fair_share
                        remaining_chars -= fair_share

                for i in range(len(new_col_widths)):
                    min_w = min(15, self.col_max_chars[i])

                    if new_col_widths[i] < min_w:
                        new_col_widths[i] = min_w

                # Narrower columns make taller rows, so fewer of them may fit
                self.trim_rows(self.fitting_rows(new_col_widths))

                cell_idx = 0

                for r_idx, row in enumerate(self.parsed_rows[: self.shown_rows]):
                    if self.is_separator_row[r_idx]:
                        continue

                    for c_idx, cell in enumerate(row[:total_cols]):
                        w = new_col_widths[c_idx]

                        lines = (
                            textwrap.wrap(cell, width=w, break_long_words=True)
                            if cell
                            else [""]
                        )

                        h = max(1, len(lines))
                        t = self.cells[cell_idx]
                        t.configure(state="normal")
                        t.delete("1.0", "end")
                        t.insert("1.0", "\n".join(lines))
                        t.configure(width=w, height=h, state="disabled")
                        self.grid_frame.grid_columnconfigure(c_idx, weight=w)
                        cell_idx += 1

            try:
                max_lines = args.tables_max_lines
            except Exception:
                max_lines = 20

            self.grid_frame.update_idletasks()
            row_heights: dict[int, int] = {}

            for widget in self.grid_frame.winfo_children():
                if widget.winfo_manager() == "grid":
                    info = widget.grid_info()  # type: ignore

                    if "row" in info:
                        r = int(info["row"])
                        h = widget.winfo_reqheight() + 2

                        if r not in row_heights or h > row_heights[r]:
                            row_heights[r] = h

            if row_heights:
                sorted_rows = [h for _, h in sorted(row_heights.items())]
                total_h = sum(sorted_rows)
                max_h = sum(sorted_rows[:max_lines])
            else:
                total_h = max_lines * 38
                max_h = max_lines * 38

            req_height = total_h

            if req_height > max_h:
                req_height = max_h

            self.container.pack_propagate(False)
            self.container.configure(width=width_pixels, height=req_height)
            self.configure(width=width_pixels)

            if self.grid_frame.winfo_reqwidth() < canvas_width:
                self.canvas.itemconfig(self.canvas_window, width=canvas_width)
            else:
                self.canvas.itemconfig(self.canvas_window, width="")
        except tk.TclError:
            pass

    def get_table_data(self) -> list[list[str]]:
        if not hasattr(self, "parsed_rows") or not hasattr(self, "is_separator_row"):
            return []

        data = []

        for r_idx, row in enumerate(self.parsed_rows):
            if r_idx < len(self.is_separator_row) and not self.is_separator_row[r_idx]:
                data.append(row)

        return data

    def copy_json(self) -> None:
        data = self.get_table_data()

        if not data:
            return

        if len(data) > 1:
            headers = data[0]
            obj_list = []

            for row in data[1:]:
                obj = {}

                for i, h in enumerate(headers):
                    val = row[i] if i < len(row) else ""
                    obj[h] = val

                obj_list.append(obj)

            utils.copy(json.dumps(obj_list, indent=2))
        else:
            utils.copy(json.dumps(data, indent=2))

    def copy_tsv(self) -> None:
        data = self.get_table_data()
        tsv = "\n".join("\t".join(row) for row in data)
        utils.copy(tsv)

    def pipe(self) -> None:
        data = self.get_table_data()

        if not data:
            return

        def ok_action(entry_text: str) -> None:
            if not entry_text:
                return

            data_m = datamanager.get()
            data_m["last_pipe_cmd_table"] = entry_text
            datamanager.save(data_m)

            if "{json}" in entry_text:
                if len(data) > 1:
                    headers = data[0]
                    obj_list = []

                    for row in data[1:]:
                        obj = {}

                        for i, h in enumerate(headers):
                            val = row[i] if i < len(row) else ""
                            obj[h] = val

                        obj_list.append(obj)
                    input_data = json.dumps(obj_list, indent=2)
                else:
                    input_data = json.dumps(data, indent=2)

                ext = "json"
            elif "{text}" in entry_text:
                input_data = self.content
                ext = "txt"
            else:
                input_data = "\n".join(
                    "\t".join(str(item) for item in row) for row in data
                )

                ext = "tsv"

            path = app.save_temp_file(input_data, ext)
            safe_path = shlex.quote(str(path))
            parsed_cmd = entry_text

            types = [
                "{json}",
                "{tsv}",
                "{text}",
                "{data}",
            ]

            for tp in types:
                if tp in parsed_cmd:
                    parsed_cmd = parsed_cmd.replace(tp, safe_path)

            if parsed_cmd != entry_text:
                cmd = parsed_cmd
            else:
                cmd = f"cat {safe_path} | {entry_text}"

            app.run_in_terminal(cmd)

        data_m = datamanager.get()
        last_pipe = data_m.get("last_pipe_cmd_table", "")
        cmds = Commands()
        cmds.add(app.lang("cmd_info"), lambda a: self.show_pipe_info())

        Dialog.show_input(
            app.lang("btn_run_cmd"), ok_action, commands=cmds, value=last_pipe
        )

    def show_pipe_info(self) -> None:
        msg = """Pipe this data into a command.
You can use {{json}}, {{text}}, {{data}}.
For example: fx {{json}} or vd --interactive {{data}}
Or just the name of the program.
It defaults to TSV (Tab Separated Values).""".format()

        Dialog.show_msgbox(app.lang("title_information"), msg)
