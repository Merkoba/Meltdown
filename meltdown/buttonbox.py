from __future__ import annotations

# Standard
import inspect
import tkinter as tk
from typing import Any
from collections.abc import Callable

# Modules
from .app import app
from .menus import Menu


class ButtonBox(tk.Frame):
    def __init__(
        self,
        parent: tk.Frame,
        text: str,
        command: Callable[..., Any] | None = None,
        when: str | None = None,
        style: str | None = None,
        width: int | None = None,
        wraplength: int = 0,
    ) -> None:
        super().__init__(parent)
        self.text = text.replace("\n", " ").replace("\r", "")
        self.custom_color = ""
        self.hover_color = ""
        style = style if style else "normal"
        when = when if when else "<ButtonRelease-1>"
        self.custom_width = width is not None
        self.width = width if width else app.theme.button_width
        self.wraplength = wraplength
        self.command = command
        self.make()
        self.set_style(style)

        if command:
            self.set_bind(when, command)

    def prepare_text(self, text: str) -> str:
        if (not self.custom_width) and (len(text) < 4):
            space = " "
            text = f"{space}{text}{space}"

        return text

    def make(self) -> None:
        pady = app.theme.button_pady
        padx = app.theme.button_padx
        text = self.prepare_text(self.text)

        self.label = tk.Label(
            self, text=text, font=app.theme.font("button"), padx=padx, pady=pady
        )

        if self.wraplength > 0:
            self.label.configure(wraplength=self.wraplength)

            def on_configure(e: Any) -> None:
                width = e.width - (padx * 2)

                if width > 10:
                    self.label.configure(wraplength=width)

            self.bind("<Configure>", on_configure, add="+")

        self.label.grid(sticky="nsew")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.label.bind("<Enter>", lambda e: self.on_enter(), add="+")
        self.label.bind("<Leave>", lambda e: self.on_leave(), add="+")
        self.label.bind("<ButtonPress-1>", lambda e: self.on_press(), add="+")
        self.label.bind("<ButtonRelease-1>", lambda e: self.on_release(e), add="+")

    def on_press(self) -> None:
        """Give some feedback while the button is being held down."""
        from .utils import utils

        if self.style == "disabled":
            return

        if self.hover_color:
            self.set_background(utils.get_hover_color(self.hover_color))

    def on_release(self, event: Any) -> None:
        """Go back to the hover or normal color depending on where the pointer is."""
        inside_x = 0 <= event.x <= self.label.winfo_width()
        inside_y = 0 <= event.y <= self.label.winfo_height()

        if inside_x and inside_y:
            self.on_enter()
        else:
            self.on_leave()

    def on_enter(self) -> None:
        if self.style == "disabled":
            return

        if self.hover_color:
            self.set_background(self.hover_color)

    def on_leave(self) -> None:
        if self.custom_color:
            self.set_background(self.custom_color)
            return

        if self.style == "normal":
            self.set_background(app.theme.button_background)
        elif self.style == "highlight":
            self.set_background(app.theme.button_highlight_background)
        elif self.style == "active":
            self.set_background(app.theme.button_active_background)
        elif self.style == "disabled":
            self.set_background(app.theme.button_disabled_background)
        elif self.style == "alt":
            self.set_background(app.theme.button_alt_background)

    def set_background(self, color: str) -> None:
        self.configure(background=color)
        self.label.configure(background=color)

    def set_bind(self, when: str, command: Callable[..., Any]) -> None:
        # Check if press/release happens on top of the button
        def on_top(event: Any) -> bool:
            widget = event.widget
            width = widget.winfo_width()
            height = widget.winfo_height()
            return bool((0 <= event.x <= width) and (0 <= event.y <= height))

        is_release = "Release" in when

        def cmd(event: Any) -> None:
            if self.style == "disabled":
                if (when == "<Button-1>") or (when == "<ButtonRelease-1>"):
                    Menu.hide_all()
                    return

            if is_release:
                if not getattr(self, f"_pressed_{when}", False):
                    return

                setattr(self, f"_pressed_{when}", False)

            if not on_top(event):
                return

            event.widget.focus_set()

            if inspect.signature(command).parameters:
                command(event)
            else:
                command()

        self.bind(when, lambda e: cmd(e), add="+")
        self.label.bind(when, lambda e: cmd(e), add="+")

        if is_release:
            press_event = when.replace("Release", "Press")

            def on_press(event: Any) -> None:
                if self.style != "disabled":
                    setattr(self, f"_pressed_{when}", True)

            self.bind(press_event, on_press, add="+")
            self.label.bind(press_event, on_press, add="+")

    def set_style(self, style: str) -> None:
        from .utils import utils

        if not self.custom_color:
            self.label.configure(foreground=app.theme.button_foreground)

        if style == "normal":
            if not self.custom_color:
                self.set_background(app.theme.button_background)
                self.hover_color = utils.get_hover_color(app.theme.button_background)

            self.configure(cursor="hand2")
        elif style == "highlight":
            if not self.custom_color:
                self.set_background(app.theme.button_highlight_background)

                self.hover_color = utils.get_hover_color(
                    app.theme.button_highlight_background
                )

            self.configure(cursor="hand2")
        elif style == "active":
            if not self.custom_color:
                self.set_background(app.theme.button_active_background)

                self.hover_color = utils.get_hover_color(
                    app.theme.button_active_background
                )

            self.configure(cursor="hand2")
        elif style == "disabled":
            if not self.custom_color:
                self.set_background(app.theme.button_disabled_background)

            self.configure(cursor="arrow")
        elif style == "alt":
            if not self.custom_color:
                self.set_background(app.theme.button_alt_background)

                self.hover_color = utils.get_hover_color(
                    app.theme.button_alt_background
                )

            self.configure(cursor="hand2")

        self.style = style

    def set_text(self, text: str) -> None:
        self.text = text.replace("\n", " ").replace("\r", "").strip()
        text = self.prepare_text(self.text)
        self.label.configure(text=text)

    def get_text(self) -> str:
        return self.text

    def set_font(self, font: tuple[str, int, str]) -> None:
        self.label.configure(font=font)

    def set_custom_color(self, color: str) -> None:
        from .utils import utils

        self.custom_color = color
        self.set_background(color)
        self.hover_color = utils.get_hover_color(color)
        font_color = utils.get_text_color(color)
        self.label.configure(foreground=font_color)

    def update_theme(self) -> None:
        from .utils import utils

        self.set_style(self.style)
        self.label.configure(font=app.theme.font("button"))

        if self.custom_color:
            self.set_background(self.custom_color)
            self.hover_color = utils.get_hover_color(self.custom_color)
            font_color = utils.get_text_color(self.custom_color)
            self.label.configure(foreground=font_color)

    def activate(self) -> None:
        if self.hover_color:
            self.set_background(self.hover_color)

    def deactivate(self) -> None:
        self.set_background(app.theme.button_background)

    def trigger_effect(self) -> None:
        steps = 5
        delay = 80

        def animate(step: int) -> None:
            if not self.winfo_exists():
                return

            if step >= steps:
                self.update_theme()
                self.on_leave()
                return

            if step % 2 == 0:
                self.set_background(app.theme.button_foreground)
                self.label.configure(foreground=app.theme.button_background)
            else:
                self.set_background(app.theme.button_background)
                self.label.configure(foreground=app.theme.button_foreground)

            self.after(delay, lambda: animate(step + 1))

        animate(0)
