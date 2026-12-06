from __future__ import annotations

# Standard
import tkinter as tk
from collections.abc import Callable

# Modules
from .args import args


class DragScroll:
    """
    Smooth, speed-capped auto-scroll while drag-selecting past a Text widget's edge.

    Tk's default autoscan scrolls by the full pointer distance (in pixels) every 50ms,
    so dragging far above the widget (where there is a lot of room) scrolls wildly
    faster than dragging below it. This replaces it with a symmetric, capped loop.

    get_bottom_margin can return the height of an overlay covering the widget's
    bottom edge (like the autohide bottom bar), so hovering it counts as "below".
    """

    interval = 25
    divisor = 4

    def __init__(
        self,
        widget: tk.Text,
        get_bottom_margin: Callable[[], int] | None = None,
    ) -> None:
        self.widget = widget
        self.get_bottom_margin = get_bottom_margin
        self.after_id = ""

        # Returning "break" stops Tk's own autoscan (class binding) from starting
        widget.bind("<B1-Leave>", lambda e: self.start(), add="+")
        widget.bind("<B1-Enter>", lambda e: self.stop(), add="+")
        widget.bind("<ButtonRelease-1>", lambda e: self.stop(), add="+")
        widget.bind("<Destroy>", lambda e: self.stop(), add="+")

    def start(self) -> str:
        if not self.after_id:
            self.tick()

        return "break"

    def stop(self) -> None:
        if self.after_id:
            try:
                self.widget.after_cancel(self.after_id)
            except tk.TclError:
                pass

            self.after_id = ""

    def tick(self) -> None:
        """Scroll one step toward the pointer and extend the selection."""
        self.after_id = ""
        w = self.widget

        try:
            x = w.winfo_pointerx() - w.winfo_rootx()
            y = w.winfo_pointery() - w.winfo_rooty()
            height = w.winfo_height()
        except tk.TclError:
            return

        if self.get_bottom_margin:
            height -= self.get_bottom_margin()

        if y < 0:
            distance = -y
            sign = -1
        elif y >= height:
            distance = y - height + 1
            sign = 1
        else:
            # Pointer is over an overlay or edge zone without being past it yet.
            # Keep polling until the button is released or the pointer re-enters.
            self.after_id = w.after(self.interval, self.tick)
            return

        # Speed grows gently with distance but is capped, same in both directions
        step = max(1, min(distance // self.divisor, args.drag_scroll_speed))
        w.yview_scroll(sign * step, "pixels")
        self.select_to(x, y)
        self.after_id = w.after(self.interval, self.tick)

    def select_to(self, x: int, y: int) -> None:
        try:
            self.widget.tk.call("::tk::TextSelectTo", self.widget, x, y)
        except tk.TclError:
            pass
