from __future__ import annotations

# Standard
import inspect
import tkinter as tk
from tkinter import ttk
from typing import Any
from collections.abc import Callable

# Modules
from .app import app
from .utils import utils
from .args import args
from .entrybox import EntryBox
from .buttonbox import ButtonBox
from .combobux import ComboBux
from .framedata import FrameData
from .wheel import wheel

Command = Callable[..., Any] | None


class WidgetUtils:
    def do_grid(
        self,
        widget: tk.Widget,
        col: int,
        padx: tuple[int, int] | None = None,
        pady: tuple[int, int] | None = None,
    ) -> None:
        if padx is not None:
            px = padx
        else:
            px = (app.theme.padx, app.theme.padx)

        if pady is not None:
            py = pady
        else:
            py = (app.theme.pady, app.theme.pady)

        widget.grid(row=0, column=col, padx=px, pady=py, sticky="ew")

    def make_frame(
        self,
        parent: tk.Frame | None = None,
        col: int = 0,
        row: int | None = None,
    ) -> FrameData:
        p = app.main_frame if parent is None else parent
        frame = tk.Frame(p)
        padx = (app.theme.frame_padx, 0)
        pady = (app.theme.frame_pady, 0)
        row = row if (row is not None) else FrameData.frame_number
        frame.grid(row=row, column=col, padx=padx, pady=pady, sticky="nsew")
        frame.bind("<Button-1>", lambda e: app.on_frame_click())
        frame.configure(background=app.theme.background_color)
        return FrameData(frame)

    def make_scrollable_frame(
        self, parent: tk.Frame, col: int
    ) -> tuple[tk.Frame, tk.Canvas]:
        canvas = tk.Canvas(parent)
        scrollbar = tk.Scrollbar(parent, orient="horizontal", command=canvas.xview)
        frame = tk.Frame(canvas, background=app.theme.background_color)

        frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(xscrollcommand=scrollbar.set)

        canvas.configure(
            borderwidth=0, highlightthickness=0, background=app.theme.background_color
        )

        canvas.grid(column=col, row=0, sticky="ew", padx=5)
        return frame, canvas

    def make_entry(
        self,
        frame_data: FrameData,
        value: str = "",
        width: int | None = None,
    ) -> EntryBox:
        w = width if width is not None else app.theme.entry_width
        widget = EntryBox(frame_data.frame, width=w, style="Normal.TEntry")
        self.do_grid(widget, col=frame_data.col)
        frame_data.col += 1

        if value:
            widget.set_text(value)

        return widget

    def get_button(
        self,
        parent: tk.Frame,
        text: str,
        command: Command = None,
        style: str | None = None,
        width: int | None = None,
        wraplength: int = 0,
    ) -> ButtonBox:
        return ButtonBox(
            parent, text, command, style=style, width=width, wraplength=wraplength
        )

    def run_command(self, command: Command, event: Any) -> None:
        if not command:
            return

        if inspect.signature(command).parameters:
            command(event)
        else:
            command()

    def make_button(
        self,
        frame_data: FrameData,
        text: str,
        command: Command = None,
        style: str | None = None,
        width: int | None = None,
        wraplength: int = 0,
    ) -> ButtonBox:
        if args.short_buttons:
            text = utils.shorten(text)

        widget = self.get_button(
            frame_data.frame,
            text,
            command,
            style=style,
            width=width,
            wraplength=wraplength,
        )

        self.do_grid(
            widget,
            col=frame_data.col,
        )

        frame_data.col += 1
        return widget

    def make_label(
        self,
        frame_data: FrameData,
        text: str,
        padx: tuple[int, int] | None = None,
        pady: tuple[int, int] | None = None,
        ignore_short: bool = False,
        colons: bool = True,
        command: Command = None,
    ) -> tk.Label:
        text = f"{text}:" if colons else text

        if args.short_labels and (not ignore_short):
            text = utils.shorten(text)

        widget = tk.Label(frame_data.frame, text=text, font=app.theme.font())

        widget.configure(
            background=app.theme.background_color, foreground=app.theme.foreground_color
        )

        if command:
            widget.bind("<Button-1>", lambda e: self.run_command(command, e))

        if args.show_labels:
            self.do_grid(widget, col=frame_data.col, padx=padx, pady=pady)

        frame_data.col += 1
        return widget

    def make_combobox(
        self,
        frame_data: FrameData,
        values: list[Any] | None = None,
        width: int | None = None,
    ) -> ttk.Combobox:
        v = values if values is not None else ["empty"]
        w = width if width is not None else app.theme.combobox_width

        widget = ttk.Combobox(
            frame_data.frame,
            values=v,
            state="readonly",
            font=app.theme.font("combobox"),
            style="Normal.TCombobox",
            width=w,
        )

        self.block_combobox_wheel(widget)
        widget.configure(cursor="hand2")
        self.do_grid(widget, col=frame_data.col)
        frame_data.col += 1
        return widget

    def make_combobux(
        self,
        frame_data: FrameData,
        items: list[tuple[str, str]] | None = None,
        width: int | None = None,
    ) -> ComboBux:
        w = width if width is not None else app.theme.combobox_width

        widget = ComboBux(
            frame_data.frame,
            state="readonly",
            font=app.theme.font("combobox"),
            style="Normal.TCombobox",
            width=w,
        )

        if items:
            widget.register_items(items)

        self.block_combobox_wheel(widget)
        widget.configure(cursor="hand2")
        self.do_grid(widget, col=frame_data.col)
        frame_data.col += 1
        return widget

    def block_combobox_wheel(self, widget: ttk.Combobox) -> None:
        """Stop the mouse wheel from changing combobox values."""

        def binder(when: str, command: Callable[..., Any]) -> None:
            widget.bind_class("TCombobox", when, command)

        def block(event: Any) -> str:
            return "break"

        # Tk 9 also scrolls comboboxes with Shift and Alt held
        for modifier in ("", "Shift", "Alt"):
            wheel.bind(binder, block, block, modifier)

    def set_select(self, widget: ttk.Combobox, value: str | float) -> None:
        if isinstance(widget, ComboBux):
            widget.set_value(str(value))
        else:
            widget.set(str(value))


widgetutils = WidgetUtils()
