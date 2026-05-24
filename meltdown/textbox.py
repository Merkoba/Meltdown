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


class TextBox(tk.Text):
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
    ) -> None:
        from .changes import Changes

        super().__init__(dialog.top_frame, undo=False)
        self.spellcheck = spellcheck
        self.configure(font=app.theme.font("textbox"))
        self.configure(width=app.theme.textbox_width, height=app.theme.textbox_height)
        self.configure(background=app.theme.textbox_background)
        self.configure(foreground=app.theme.textbox_foreground)
        self.configure(insertbackground=app.theme.textbox_insert)
        self.configure(borderwidth=0)
        self.configure(highlightthickness=app.theme.textbox_border_width)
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

        self.changes = Changes(self)

    def set_binds(self) -> None:
        self.bind("<ButtonRelease-3>", lambda e: self.right_click(e))
        self.bind("<Tab>", lambda e: self.on_tab())
        self.bind("<Return>", lambda e: self.on_enter())
        self.bind("<Escape>", lambda e: self.dialog.hide())
        self.bind("<Control-KeyPress-a>", lambda e: self.select_all())
        self.bind("<Left>", lambda e: self.on_left())
        self.bind("<Right>", lambda e: self.on_right())
        self.bind("<Prior>", lambda e: self.on_page_up())  # PageUp
        self.bind("<Next>", lambda e: self.on_page_down())  # PageDown

        if self.spellcheck:
            self.bind("<KeyRelease>", lambda e: spellcheck.check(self))
            self.bind("<FocusIn>", lambda e: spellcheck.check(self))
            self.bind("<Map>", lambda e: spellcheck.check(self))

        if args.drag_and_drop:
            self.drop_target_register(DND_TEXT, DND_FILES)  # type: ignore
            self.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

    def get_selected_text(self, widget: tk.Text | None = None) -> str:
        if not widget:
            widget = self

        try:
            start = widget.index(tk.SEL_FIRST)
            end = widget.index(tk.SEL_LAST)
            return widget.get(start, end)
        except tk.TclError:
            return ""

    def on_tab(self) -> str:
        from .autocomplete import autocomplete

        autocomplete.check(widget=self)
        return "break"

    def right_click(self, event: Any) -> None:
        click_index = self.index(f"@{event.x},{event.y}")
        tags = self.tag_names(click_index)

        if self.spellcheck and ("misspelled" in tags):
            spellcheck.show_menu(self, event, click_index)
            return

        if not self.on_right_click:
            return

        self.on_right_click(event, self)

    def replace_word(self, start: str, end: str, new_word: str) -> None:
        yview = self.yview()
        self.delete(start, end)
        self.insert(start, new_word)

        if self.spellcheck:
            spellcheck.check(self)

        self.changes.on_change()
        self.yview_moveto(yview[0])

    def get_ans(self) -> dict[str, Any]:
        return {"text": self.get_text(), "maxed": self.maxed}

    def ok(self) -> None:
        ans = self.get_ans()
        ans["alt"] = False
        self.dialog.hide()
        self.cmd_ok(ans)

    def ok_alt(self) -> None:
        ans = self.get_ans()
        ans["alt"] = True
        self.dialog.hide()
        self.cmd_ok(ans)

    def cancel(self) -> None:
        ans = self.get_ans()
        self.dialog.hide()

        if self.cmd_cancel:
            self.cmd_cancel(ans)

    def on_enter(self) -> None:
        if keyboard.ctrl:
            self.ok()

    def get_text(self) -> str:
        text = self.get("1.0", tk.END).strip()
        return utils.remove_multiple_lines(text).strip()

    def change_value(self) -> str:
        return self.get_text()

    def max(self) -> None:
        if self.maxed:
            value = self.get_text()
            self.dialog.hide()

            Dialog.show_textbox(
                self.dialog.id_,
                self.text,
                self.cmd_ok,
                self.cmd_cancel,
                value=value,
                on_right_click=self.on_right_click,
                ok_label=self.ok_label,
                commands=self.commands,
                show_cancel=self.show_cancel,
                spellcheck=self.spellcheck,
            )
        else:
            self.maximize()
            self.maxed = True

    def select_all(self) -> str:
        self.tag_add("sel", "1.0", tk.END)
        return "break"

    def deselect_all(self) -> None:
        self.tag_remove("sel", "1.0", tk.END)

    def maximize(self) -> None:
        self.dialog.root.place(
            x=0,
            y=0,
            width=app.main_frame.winfo_width(),
            height=app.main_frame.winfo_height(),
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
        insert_index = self.index(tk.INSERT)
        line = int(insert_index.split(".")[0])
        s_start = f"{line}.{start}"
        s_end = f"{line}.{start + chars}"
        self.delete(s_start, s_end)

    def insert_text(self, text: str, index: int = -1) -> None:
        insert_index = self.index(tk.INSERT)

        if index < 0:
            index = int(insert_index.split(".")[1])

        line = int(insert_index.split(".")[0])
        s_index = f"{line}.{index}"
        self.insert(s_index, text)
        self.changes.on_change()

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

    def on_right(self) -> str:
        if keyboard.ctrl or keyboard.shift:
            return ""

        if self.tag_ranges("sel"):
            self.mark_set(tk.INSERT, tk.SEL_LAST)
            self.tag_remove(tk.SEL, "1.0", tk.END)
            return "break"

        return ""

    def focus_end(self) -> None:
        self.focus_set()
        self.move_to_end()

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

    def paste(self) -> None:
        try:
            text = utils.get_paste()

            if not text:
                return

            if self.get_selected_text():
                start = self.index(tk.SEL_FIRST)
                end = self.index(tk.SEL_LAST)
                self.delete(start, end)
                self.insert(tk.INSERT, text)
            else:
                self.set_text(text)

            self.focus_end()
        except tk.TclError:
            pass

    def clear(self) -> None:
        self.set_text("")
        self.focus_end()

    def on_drop(self, event: Any) -> str:
        self.insert_text(event.data)
        self.focus_set()
        return "break"

    def to_bottom(self) -> None:
        self.yview_moveto(1.0)

    def space_item(self, item: str) -> None:
        current_text = self.get_text()
        new_text = f"{current_text}\n\n{item}\n\n".strip()
        new_text = utils.remove_multiple_lines(new_text)
        self.set_text(new_text)
        self.to_bottom()
        self.focus_end()
