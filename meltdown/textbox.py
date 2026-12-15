from __future__ import annotations

# Standard
import tkinter as tk
from tkinter import ttk
from typing import Any
from collections.abc import Callable

# Libraries
from tkinterdnd2 import DND_TEXT, DND_FILES  # type: ignore

# Modules
from .app import app
from .args import args
from .utils import utils
from .dialogs import Dialog, Commands
from .keyboard import keyboard
from .spellcheck import spellcheck
from .textinput import TextInput
from .wheel import wheel


class TextBox(TextInput):
    def __init__(
        self,
        dialog: Dialog,
        text: str,
        cmd_ok: Callable[..., Any],
        cmd_cancel: Callable[..., Any] | None = None,
        on_right_click: Callable[..., Any] | None = None,
        spellcheck: bool = True,
        commands: Commands | None = None,
        show_cancel: bool = True,
        ok_label: str = "Ok",
        font: tuple[str, int, str] | None = None,
        on_wheel_up: Callable[..., Any] | None = None,
        on_wheel_down: Callable[..., Any] | None = None,
        on_ctrl_plus: Callable[..., Any] | None = None,
        on_ctrl_minus: Callable[..., Any] | None = None,
        on_ctrl_zero: Callable[..., Any] | None = None,
        border: bool = True,
    ) -> None:
        super().__init__(dialog.top_frame, undo=False)
        self.use_spellcheck = spellcheck
        self.border = border

        if font:
            self.configure(font=font)
        else:
            self.configure(font=app.theme.font("textbox"))

        self.configure(width=app.theme.textbox_width, height=app.theme.textbox_height)
        self.configure(background=app.theme.textbox_background)
        self.configure(foreground=app.theme.textbox_foreground)
        self.configure(insertbackground=app.theme.textbox_insert)
        self.configure(borderwidth=0)
        self.configure(highlightthickness=self.get_border_width())
        self.configure(padx=app.theme.textbox_padx, pady=app.theme.textbox_pady)
        self.configure(highlightbackground=app.theme.textbox_border_color)
        self.configure(highlightcolor=app.theme.textbox_border_focus_color)

        scrollbar_y = ttk.Scrollbar(
            dialog.top_frame, orient=tk.VERTICAL, style="Dialog.Vertical.TScrollbar"
        )

        scrollbar_x = ttk.Scrollbar(
            dialog.top_frame, orient=tk.HORIZONTAL, style="Dialog.Horizontal.TScrollbar"
        )

        self.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        if args.wrap_textbox:
            self.configure(wrap=tk.WORD)
        else:
            self.configure(wrap=tk.NONE)

        scrollbar_y.configure(command=self.yview)
        scrollbar_x.configure(command=self.xview)
        self.maxed = False
        self.dialog = dialog
        self.cmd_ok = cmd_ok
        self.cmd_cancel = cmd_cancel
        self.on_right_click = on_right_click
        self.cmd_wheel_up = on_wheel_up
        self.cmd_wheel_down = on_wheel_down
        self.cmd_ctrl_plus = on_ctrl_plus
        self.cmd_ctrl_minus = on_ctrl_minus
        self.cmd_ctrl_zero = on_ctrl_zero
        self.text = text
        self.commands = commands
        self.show_cancel = show_cancel
        self.ok_label = ok_label
        self.set_binds()
        self.grid(row=0, column=0, padx=3, pady=3, sticky="nsew")

        if args.scrollbars:
            scrollbar_y.grid(row=0, column=1, sticky="ns")

            if not args.wrap_textbox:
                scrollbar_x.grid(row=1, column=0, sticky="ew")

    def get_border_width(self) -> int:
        """Width of the outline around the text, zero when it was disabled."""
        return app.theme.textbox_border_width if self.border else 0

    def update_theme(self) -> None:
        self.configure(font=app.theme.font("textbox"))
        self.configure(background=app.theme.textbox_background)
        self.configure(foreground=app.theme.textbox_foreground)
        self.configure(insertbackground=app.theme.textbox_insert)
        self.configure(highlightthickness=self.get_border_width())
        self.configure(highlightbackground=app.theme.textbox_border_color)
        self.configure(highlightcolor=app.theme.textbox_border_focus_color)

    def set_binds(self) -> None:
        self.bind("<ButtonRelease-3>", lambda e: self.right_click(e))
        self.bind("<Tab>", lambda e: self.on_tab())
        self.bind("<Return>", lambda e: self.on_enter())
        self.bind("<Escape>", lambda e: self.dialog.hide())
        self.bind("<Control-KeyPress-a>", lambda e: self.select_all())
        self.bind("<Control-KeyPress-v>", lambda e: self.paste())
        self.bind("<Control-KeyPress-V>", lambda e: self.paste())
        self.bind("<Left>", lambda e: self.on_left())
        self.bind("<Right>", lambda e: self.on_right())
        self.bind("<Prior>", lambda e: self.on_page_up())  # PageUp
        self.bind("<Next>", lambda e: self.on_page_down())  # PageDown
        self.bind("<Control-KeyPress-equal>", lambda e: self.on_ctrl_plus())
        self.bind("<Control-KeyPress-minus>", lambda e: self.on_ctrl_minus())
        self.bind("<Control-KeyPress-0>", lambda e: self.on_ctrl_zero())

        wheel.bind(
            self.bind,
            lambda e: self.on_wheel_up(),
            lambda e: self.on_wheel_down(),
            "Control",
        )

        if self.use_spellcheck:
            self.bind("<KeyRelease>", lambda e: self.spellcheck())
            self.bind("<FocusIn>", lambda e: self.spellcheck())
            self.bind("<Map>", lambda e: self.spellcheck())

        if args.drag_and_drop:
            self.drop_target_register(DND_TEXT, DND_FILES)  # type: ignore
            self.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

    def spellcheck(self) -> None:
        spellcheck.check(self, self.dialog.id)

    def on_tab(self) -> str:
        from .autocomplete import autocomplete

        autocomplete.check(widget=self)
        return "break"

    def right_click(self, event: Any) -> None:
        click_index = self.index(f"@{event.x},{event.y}")
        tags = self.tag_names(click_index)

        if self.use_spellcheck and ("misspelled" in tags):
            spellcheck.show_menu(self, event, click_index)
            return

        if not self.on_right_click:
            return

        self.on_right_click(event, self)

    def get_ans(self) -> dict[str, Any]:
        return {"text": self.get_text(), "maxed": self.maxed}

    def ok(self) -> None:
        ans = self.get_ans()
        ans["alt"] = False
        self.dialog.on_hide_event = None
        self.dialog.hide()
        self.cmd_ok(ans)

    def ok_alt(self) -> None:
        ans = self.get_ans()
        ans["alt"] = True
        self.dialog.on_hide_event = None
        self.dialog.hide()
        self.cmd_ok(ans)

    def cancel(self) -> None:
        ans = self.get_ans()
        self.dialog.on_hide_event = None
        self.dialog.hide()

        if self.cmd_cancel:
            self.cmd_cancel(ans)

    def on_enter(self) -> None:
        if keyboard.ctrl:
            self.ok()

    def max(self) -> None:
        if self.maxed:
            self.unmaximize()
            self.maxed = False
        else:
            self.maximize()
            self.maxed = True

    def unmaximize(self) -> None:
        self.dialog.root.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            x="",
            y="",
            relwidth="",
            relheight="",
        )

        self.dialog.root.grid_columnconfigure(0, weight=0)
        self.dialog.root.grid_rowconfigure(0, weight=0)
        self.dialog.main.grid_columnconfigure(0, weight=0)
        self.dialog.main.grid_rowconfigure(0, weight=0)
        self.dialog.container.grid_columnconfigure(0, weight=0)
        self.dialog.container.grid_rowconfigure(1, weight=0)
        self.dialog.top_frame.grid_columnconfigure(0, weight=0)
        self.dialog.top_frame.grid_rowconfigure(0, weight=0)
        self.focus_set()

    def maximize(self) -> None:
        self.dialog.root.place(
            x=0,
            y=0,
            relwidth=1.0,
            relheight=1.0,
        )

        self.dialog.root.grid_columnconfigure(0, weight=1)
        self.dialog.root.grid_rowconfigure(0, weight=1)
        self.dialog.main.grid_columnconfigure(0, weight=1)
        self.dialog.main.grid_rowconfigure(0, weight=1)
        self.dialog.container.grid_columnconfigure(0, weight=1)
        self.dialog.container.grid_rowconfigure(1, weight=1)
        self.dialog.top_frame.grid_columnconfigure(0, weight=1)
        self.dialog.top_frame.grid_rowconfigure(0, weight=1)

        self.focus_set()

    def set_text(self, text: str, on_change: bool = True) -> None:
        self.delete("1.0", tk.END)
        self.insert("1.0", text)

        if on_change:
            self.changes.on_change()

    def delete_text(self, start: int, chars: int) -> None:
        insert_line = self.index(tk.INSERT).split(".")[0]
        start_index = f"{insert_line}.{start}"
        end_index = f"{start_index}+{chars}c"
        self.delete(start_index, end_index)

    def insert_text(
        self,
        text: str,
        index: int = -1,
        add_space: bool = False,
    ) -> None:
        if index < 0:
            insert_index = self.index(tk.INSERT)
        else:
            insert_line = self.index(tk.INSERT).split(".")[0]
            insert_index = f"{insert_line}.{index}"

        line_end = self.index(f"{insert_index} lineend")
        at_end_of_line = self.compare(insert_index, "==", line_end)

        if at_end_of_line:
            if add_space and text:
                if text[-1] != " ":
                    text += " "

        self.insert(insert_index, text)
        new_index = f"{insert_index}+{len(text)}c"

        if add_space and not at_end_of_line:
            next_char = self.get(new_index, f"{new_index}+1c")

            if next_char == " ":
                new_index = f"{new_index}+1c"

        self.mark_set(tk.INSERT, new_index)
        self.see(tk.INSERT)

    def on_left(self) -> str:
        if keyboard.ctrl or keyboard.shift:
            return ""

        if self.tag_ranges("sel"):
            self.mark_set(tk.INSERT, tk.SEL_FIRST)
            self.tag_remove(tk.SEL, "1.0", tk.END)
            return "break"

        return ""

    def on_page_up(self) -> str:
        self.yview_scroll(-1, "pages")
        self.mark_set(tk.INSERT, self.index("@0,0"))
        self.see(tk.INSERT)
        return "break"

    def on_page_down(self) -> str:
        self.yview_scroll(1, "pages")
        self.mark_set(tk.INSERT, self.index(f"@0,{self.winfo_height()}"))
        self.see(tk.INSERT)
        return "break"

    def on_wheel_up(self) -> str:
        if self.cmd_wheel_up:
            self.cmd_wheel_up()
            return "break"

        return ""

    def on_wheel_down(self) -> str:
        if self.cmd_wheel_down:
            self.cmd_wheel_down()
            return "break"

        return ""

    def on_ctrl_plus(self) -> str:
        if self.cmd_ctrl_plus:
            self.cmd_ctrl_plus()
            return "break"

        return ""

    def on_ctrl_minus(self) -> str:
        if self.cmd_ctrl_minus:
            self.cmd_ctrl_minus()
            return "break"

        return ""

    def on_ctrl_zero(self) -> str:
        if self.cmd_ctrl_zero:
            self.cmd_ctrl_zero()
            return "break"

        return ""

    def on_right(self) -> str:
        if keyboard.ctrl or keyboard.shift:
            return ""

        if self.tag_ranges("sel"):
            self.mark_set(tk.INSERT, tk.SEL_LAST)
            self.tag_remove(tk.SEL, "1.0", tk.END)
            return "break"

        return ""

    def focus_start(self) -> None:
        self.focus_set()
        self.move_to_start()

    def move_to_start(self) -> None:
        self.mark_set(tk.INSERT, "1.0")
        self.see("1.0")

    def move_to_end(self) -> None:
        self.mark_set(tk.INSERT, tk.END)
        self.see(tk.END)

    def copy(self) -> None:
        text = self.get_selected_text()

        if not text:
            text = self.get_text()

        if not text:
            return

        utils.copy(text)
        self.focus_end()

    def clear(self) -> None:
        self.set_text("")
        self.focus_end()

    def on_drop(self, event: Any) -> str:
        self.insert_text(event.data)
        self.focus_set()
        return "break"

    def space_item(self, item: str) -> None:
        current_text = self.get_text()
        new_text = f"{current_text}\n\n{item}\n\n".strip()
        new_text = utils.remove_multiple_lines(new_text)
        self.set_text(new_text)
        self.to_bottom()
        self.focus_end()
