# Standard
import tkinter as tk
from typing import Any

# Modules
from .app import app
from .args import args


# Modules
from .buttonbox import ButtonBox
from .tooltips import ToolTip
from .autoscroll import autoscroll
from .wheel import wheel


class Bottom(tk.Frame):
    def __init__(self, parent: tk.Frame, tab_id: str) -> None:
        super().__init__(parent)
        self.bottom_text = app.lang("bottom_button")

        self.bottom_button = ButtonBox(
            self, text=self.bottom_text, command=self.to_bottom
        )

        ToolTip(self.bottom_button, app.lang("tip_bottom_button"))

        self.bottom_button.grid(row=0, column=0, sticky="nsew")
        self.bind_wheel(self.bottom_button)

        self.up_button = ButtonBox(
            self, text=app.lang("bottom_button_up"), command=self.on_up
        )

        self.up_button.grid(row=0, column=1, sticky="nsew")
        self.bind_wheel(self.up_button)
        ToolTip(self.up_button, app.lang("tip_bottom_button_up"))

        self.down_button = ButtonBox(
            self, text=app.lang("bottom_button_down"), command=self.on_down
        )

        self.down_button.grid(row=0, column=2, sticky="nsew")
        self.bind_wheel(self.down_button)
        ToolTip(self.down_button, app.lang("tip_bottom_button_down"))

        self.autoscroll_slower_button = ButtonBox(
            self, text="-", command=lambda: autoscroll.slower(tab_id), style="alt"
        )

        self.autoscroll_button = ButtonBox(
            self,
            text=autoscroll.get_text(tab_id),
            command=lambda a: self.autoscroll_down(True),
            style="alt",
        )

        self.autoscroll_faster_button = ButtonBox(
            self, text="+", command=lambda: autoscroll.faster(tab_id), style="alt"
        )

        self.autoscroll_hard_button = ButtonBox(
            self,
            text="▼",
            command=lambda: autoscroll.start(tab_id=tab_id, persistent=True),
            style="alt",
        )

        self.autoscroll_slower_button.set_bind(
            "<Button-2>", lambda e: autoscroll.slowest(tab_id)
        )

        self.autoscroll_faster_button.set_bind(
            "<Button-2>", lambda e: autoscroll.fastest(tab_id)
        )

        self.autoscroll_hard_button.set_bind(
            "<Button-3>",
            lambda e: autoscroll.start(direction="up", tab_id=tab_id, persistent=True),
        )

        ToolTip(self.autoscroll_slower_button, app.lang("tip_autoscroll_slower"))
        ToolTip(self.autoscroll_button, app.lang("tip_autoscroll"))
        ToolTip(self.autoscroll_faster_button, app.lang("tip_autoscroll_faster"))
        ToolTip(self.autoscroll_hard_button, app.lang("tip_autoscroll_persistent"))

        if args.show_autoscroll:
            self.autoscroll_slower_button.grid(row=0, column=4, sticky="nsew")
            self.autoscroll_button.grid(row=0, column=5, sticky="nsew")
            self.autoscroll_faster_button.grid(row=0, column=6, sticky="nsew")
            self.autoscroll_hard_button.grid(row=0, column=7, sticky="nsew")

        self.autoscroll_button.set_bind(
            "<Button-2>", lambda e: autoscroll.reset(tab_id)
        )

        self.autoscroll_button.set_bind("<Button-3>", lambda e: self.autoscroll_up())

        def autoscroll_wheel(button: Any) -> None:
            wheel.bind(
                button.set_bind,
                lambda e: autoscroll.faster(tab_id),
                lambda e: autoscroll.slower(tab_id),
            )

        autoscroll_wheel(self.autoscroll_slower_button)
        autoscroll_wheel(self.autoscroll_button)
        autoscroll_wheel(self.autoscroll_faster_button)
        autoscroll_wheel(self.autoscroll_hard_button)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.parent = parent
        self.tab_id = tab_id
        self.visible = True
        self.delay = 500
        self.show_debouncer = ""
        self.buttons_enabled = True

        if args.bottom_autohide:
            self.place(relx=0.5, rely=1.0, anchor="s", relwidth=1.0)
            self.place_forget()
            self.visible = False
        else:
            self.grid(row=2, column=0, columnspan=2, sticky="nsew")

    def do_show(self) -> None:
        if (not args.bottom) or (not self.visible):
            return

        if args.bottom_autohide:
            self.grid_forget()
            self.place(relx=0.5, rely=1.0, anchor="s", relwidth=1.0)
        else:
            self.place_forget()
            self.grid(row=2, column=0, columnspan=2, sticky="nsew")

    def cancel_show(self) -> None:
        if not self.show_debouncer:
            return

        app.root.after_cancel(self.show_debouncer)
        self.show_debouncer = ""

    def show(self) -> None:
        if not args.bottom_autohide:
            self.bottom_button.set_style("normal")
            self.bottom_button.set_text(self.bottom_text)
            self.up_button.set_style("normal")
            self.up_button.set_text("Up")
            self.down_button.set_style("normal")
            self.down_button.set_text("Down")
            self.autoscroll_button.set_text(autoscroll.get_text(self.tab_id))
            self.check_autoscroll()
            self.buttons_enabled = True
            self.place_forget()
            self.grid(row=2, column=0, columnspan=2, sticky="nsew")
            self.visible = True
            return

        if (not args.bottom) or self.visible or (not app.exists()):
            return

        self.check_autoscroll()
        self.visible = True
        self.show_debouncer = app.root.after(self.delay, self.do_show)

    def hide(self) -> None:
        if not args.bottom_autohide:
            self.place_forget()
            self.grid(row=2, column=0, columnspan=2, sticky="nsew")
            self.visible = True
            return

        if (not self.visible) or (not app.exists()):
            return

        self.cancel_show()
        self.visible = False
        self.grid_forget()
        self.place_forget()

    def to_top(self) -> None:
        from .display import display

        display.to_top(self.tab_id)

    def to_bottom(self) -> None:
        from .display import display

        display.to_bottom(self.tab_id)

    def scroll_up(self) -> None:
        from .display import display

        ToolTip.hide_all()
        display.scroll_up(self.tab_id, disable_autoscroll=True)

    def scroll_down(self) -> None:
        from .display import display

        ToolTip.hide_all()
        display.scroll_down(self.tab_id, disable_autoscroll=True)

    def set_text(self, text: str) -> None:
        self.bottom_button.set_text(text)

    def autoscroll_up(self) -> None:
        autoscroll.toggle("up", tab_id=self.tab_id)

    def autoscroll_down(self, force: bool = False) -> None:
        autoscroll.toggle("down", tab_id=self.tab_id, force=force)

    def check_enabled(self) -> bool:
        return self.visible and self.buttons_enabled and app.exists()

    def on_autoscroll_enabled(self) -> None:
        if not self.check_enabled():
            return

        self.autoscroll_button.set_style("active")

    def on_autoscroll_disabled(self) -> None:
        if not self.check_enabled():
            return

        self.autoscroll_button.set_style("alt")

    def check_autoscroll(self) -> None:
        if autoscroll.is_enabled(self.tab_id):
            self.autoscroll_button.set_style("active")
        else:
            self.autoscroll_button.set_style("alt")

    def on_up(self) -> None:
        from .display import display

        display.scroll_item_up()

    def on_down(self) -> None:
        from .display import display

        display.scroll_item_down()

    def bind_wheel(self, button: ButtonBox) -> None:
        button.set_bind("<Button-2>", lambda e: self.autoscroll_down())
        button.set_bind("<Button-3>", lambda e: self.to_top())

        wheel.bind(
            button.set_bind,
            lambda e: self.scroll_up(),
            lambda e: self.scroll_down(),
        )

    def update_theme(self) -> None:
        self.bottom_button.update_theme()
        self.up_button.update_theme()
        self.down_button.update_theme()
        self.autoscroll_slower_button.update_theme()
        self.autoscroll_button.update_theme()
        self.autoscroll_faster_button.update_theme()
        self.autoscroll_hard_button.update_theme()
