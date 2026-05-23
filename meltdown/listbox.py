from __future__ import annotations

# Standard
import tkinter as tk
from tkinter import ttk
from pathlib import Path

# Modules
from .app import app
from .tooltips import ToolTip


class ListBox(tk.Frame):
    def __init__(self, parent: tk.Widget, *args: any, **kwargs: any) -> None:
        super().__init__(parent, *args, **kwargs)
        self.configure(background=app.theme.dialog_background)
        self.items: list[tk.Frame] = []

        self.canvas = tk.Canvas(
            self,
            borderwidth=0,
            highlightthickness=0,
            background=app.theme.dialog_background
        )
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner_frame = tk.Frame(self.canvas, background=app.theme.dialog_background)

        self.inner_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self._drag_item: tk.Widget | None = None

        def _on_mousewheel(event: tk.Event) -> None:
            if event.num == 4 or getattr(event, "delta", 0) > 0:
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5 or getattr(event, "delta", 0) < 0:
                self.canvas.yview_scroll(1, "units")

        self.canvas.bind("<Button-4>", _on_mousewheel)
        self.canvas.bind("<Button-5>", _on_mousewheel)
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        self.inner_frame.bind("<Button-4>", _on_mousewheel)
        self.inner_frame.bind("<Button-5>", _on_mousewheel)
        self.inner_frame.bind("<MouseWheel>", _on_mousewheel)

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _format_size(self, size_bytes: int) -> str:
        kb = size_bytes / 1024.0
        mb = kb / 1024.0
        gb = mb / 1024.0
        if gb >= 1.0:
            return f"{gb:.2f} GB"
        elif mb >= 1.0:
            return f"{mb:.2f} MB"
        else:
            return f"{kb:.2f} KB"

    def add_file(self, file_path: str) -> None:
        path = Path(file_path)

        try:
            size_bytes = path.stat().st_size
        except Exception:
            size_bytes = 0

        size_str = self._format_size(size_bytes)
        tooltip_text = f"{path.resolve()}\n{size_str}"

        bg_color = app.theme.button_background
        fg_color = app.theme.button_foreground

        item_frame = tk.Frame(self.inner_frame, background=bg_color, pady=2, padx=4)
        item_frame.pack(fill="x", padx=2, pady=2)
        item_frame.file_path = str(path)  # type: ignore

        lbl = tk.Label(
            item_frame,
            text=path.name,
            background=bg_color,
            foreground=fg_color,
            anchor="w",
            font=app.theme.font()
        )
        lbl.pack(side="left", fill="x", expand=True)

        btn_rm = tk.Label(
            item_frame,
            text="✕",
            background=bg_color,
            foreground=fg_color,
            cursor="hand2",
            font=app.theme.font()
        )
        btn_rm.pack(side="right", padx=5)
        btn_rm.bind("<ButtonRelease-1>", lambda e, f=item_frame: self.remove_item(f))

        ToolTip(item_frame, tooltip_text)
        ToolTip(lbl, tooltip_text)

        for w in (item_frame, lbl):
            w.bind("<ButtonPress-1>", self._on_drag_start)
            w.bind("<B1-Motion>", self._on_drag_motion)
            w.bind("<ButtonRelease-1>", self._on_drag_stop)

        self.items.append(item_frame)

    def remove_item(self, item_frame: tk.Frame) -> None:
        if item_frame in self.items:
            self.items.remove(item_frame)
        item_frame.destroy()

    def _get_item_frame(self, widget: tk.Widget) -> tk.Widget:
        while widget and widget.master != self.inner_frame:
            widget = widget.master
        return widget

    def _on_drag_start(self, event: tk.Event) -> None:
        self._drag_item = self._get_item_frame(event.widget)
        if self._drag_item:
            self._drag_item.lift()

    def _on_drag_motion(self, event: tk.Event) -> None:
        if not self._drag_item:
            return

        ToolTip.hide_all()

        y = self.inner_frame.winfo_pointery() - self.inner_frame.winfo_rooty()
        siblings = self.inner_frame.winfo_children()

        for sibling in siblings:
            if sibling == self._drag_item:
                continue

            sy = sibling.winfo_y()
            sh = sibling.winfo_height()

            if sy <= y <= sy + sh:
                if y < sy + (sh / 2):
                    self._drag_item.pack(before=sibling)
                else:
                    self._drag_item.pack(after=sibling)
                break

    def _on_drag_stop(self, event: tk.Event) -> None:
        self._drag_item = None
        self.items = [w for w in self.inner_frame.winfo_children() if w in self.items]

    def get_files(self) -> list[str]:
        return [getattr(item, 'file_path', '') for item in self.items]

    def clear(self) -> None:
        for item in list(self.items):
            self.remove_item(item)