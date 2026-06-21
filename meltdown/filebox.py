from __future__ import annotations

# Standard
import re
import tkinter as tk
from typing import Any
from pathlib import Path
from tkinter import ttk

# Libraries
from tkinterdnd2 import DND_FILES  # type: ignore

# Modules
from .app import app
from .utils import utils
from .args import args
from .tooltips import ToolTip
from .menus import Menu


class FileBox(tk.Frame):
    def __init__(self, parent: tk.Widget, *pargs: Any, **kwargs: Any) -> None:
        super().__init__(parent, *pargs, **kwargs)
        self.configure(background=app.theme.dialog_background)
        self.items: list[tk.Frame] = []
        self.dragged = False
        self.clicked_item: tk.Widget | None = None

        self.canvas = tk.Canvas(
            self,
            borderwidth=0,
            highlightthickness=0,
            background=app.theme.dialog_background,
            width=app.theme.box_width,
            height=app.theme.box_height,
        )

        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )

        self.inner_frame = tk.Frame(self.canvas, background=app.theme.dialog_background)

        self.inner_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.inner_frame, anchor="nw"
        )

        self.canvas.configure(yscrollcommand=self.set_scrollbar)  # type: ignore
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.drag_item: tk.Widget | None = None
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Button-4>", self.on_mousewheel)
        self.canvas.bind("<Button-5>", self.on_mousewheel)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.inner_frame.bind("<Button-4>", self.on_mousewheel)
        self.inner_frame.bind("<Button-5>", self.on_mousewheel)
        self.inner_frame.bind("<MouseWheel>", self.on_mousewheel)
        self.is_maximized = False
        self.orig_width = self.canvas.cget("width")
        self.orig_height = self.canvas.cget("height")

        if args.drag_and_drop:
            self.drop_target_register(DND_FILES)  # type: ignore
            self.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

    def on_click(self, event: Any) -> None:
        Menu.hide_all()

    def on_mousewheel(self, event: Any) -> None:
        if not self.scrollbar.winfo_ismapped():
            return

        if event.num == 4 or getattr(event, "delta", 0) > 0:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5 or getattr(event, "delta", 0) < 0:
            self.canvas.yview_scroll(1, "units")

    def set_scrollbar(self, first: str, last: str) -> None:
        self.scrollbar.set(first, last)

        if float(first) <= 0.0 and float(last) >= 1.0:
            if self.scrollbar.winfo_ismapped():
                self.scrollbar.pack_forget()
        elif not self.scrollbar.winfo_ismapped():
            self.scrollbar.pack(side="right", fill="y")

    def on_canvas_configure(self, event: Any) -> None:
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def format_size(self, size_bytes: int) -> str:
        kb = size_bytes / 1024.0
        mb = kb / 1024.0
        gb = mb / 1024.0

        if gb >= 1.0:
            return f"{gb:.2f} GB"

        if mb >= 1.0:
            return f"{mb:.2f} MB"

        return f"{kb:.2f} KB"

    def add_file(self, file_path: str, replace_item: tk.Frame | None = None) -> None:
        from .display import display

        files = self.get_files()

        if file_path in files:
            return

        path = Path(file_path)
        is_tab = utils.is_tab_page(file_path)

        if is_tab:
            conv_id, conv_mode = utils.extract_tab_page(file_path)
            tab = display.get_tab_by_conversation_id(conv_id)

            if not tab:
                return

            if conv_mode:
                tooltip_text = f"{tab.page.name}\n{conv_id} ({conv_mode})"
            else:
                tooltip_text = f"{tab.page.name}\n{conv_id}"

            text = tab.page.name
        else:
            try:
                size_bytes = path.stat().st_size
            except Exception:
                size_bytes = 0

            size_str = self.format_size(size_bytes)
            tooltip_text = f"{path.resolve()}\n{size_str}"
            text = path.name

        bg_color = app.theme.button_background
        fg_color = app.theme.button_foreground

        item_frame = tk.Frame(
            self.inner_frame, background=bg_color, pady=2, padx=4, cursor="hand2"
        )

        if replace_item and replace_item in self.items:
            item_frame.pack(before=replace_item, fill="x", padx=2, pady=2)
        else:
            item_frame.pack(fill="x", padx=2, pady=2)

        item_frame.file_path = str(path)  # type: ignore

        btn_rm = tk.Label(
            item_frame,
            text="✕",
            background=bg_color,
            foreground=fg_color,
            cursor="hand2",
            font=app.theme.font(),
        )

        btn_rm.pack(side="right", padx=5)
        btn_rm.bind("<ButtonPress-1>", lambda e, f=item_frame: self.remove_item(f))  # type: ignore

        lbl = tk.Label(
            item_frame,
            text=text,
            background=bg_color,
            foreground=fg_color,
            anchor="w",
            font=app.theme.font(),
            cursor="hand2",
        )

        lbl.pack(side="left", fill="x", expand=True)

        ToolTip(item_frame, tooltip_text)
        ToolTip(lbl, tooltip_text)

        for w in (item_frame, lbl):
            w.bind("<B1-Motion>", self.on_drag_motion)
            w.bind("<ButtonPress-1>", self.on_drag_start)
            w.bind("<ButtonRelease-1>", lambda e, p=file_path: self.on_file_click(e, p))  # type: ignore
            w.bind("<ButtonRelease-1>", self.on_drag_stop, add="+")
            w.bind("<Button-2>", self.on_middle_click)

        for w in (item_frame, lbl, btn_rm):
            w.bind("<Button-2>", self.on_middle_click)
            w.bind("<Button-4>", self.on_mousewheel)
            w.bind("<Button-5>", self.on_mousewheel)
            w.bind("<MouseWheel>", self.on_mousewheel)

        if replace_item and replace_item in self.items:
            idx = self.items.index(replace_item)
            self.items.insert(idx, item_frame)
            self.remove_item(replace_item)
        else:
            self.items.append(item_frame)
            self.after(10, lambda: self.canvas.yview_moveto(1.0))

        self.save_files()

    def on_file_click(self, event: Any, file_path: str) -> None:
        from .display import display

        clicked = getattr(self, "clicked_item", None)
        self.clicked_item = None

        if clicked != self.get_item_frame(event.widget):
            return

        if Menu.current_menu:
            Menu.hide_all()
            return

        if self.dragged:
            return

        if utils.is_tab_page(file_path):
            conv_id, _conv_mode = utils.extract_tab_page(file_path)
            tab = display.get_tab_by_conversation_id(conv_id)

            if tab:
                display.select_tab(tab.tab_id)
        else:
            app.open_generic(file_path)

    def on_middle_click(self, event: Any) -> None:
        if self.dragged:
            return

        self.remove_item(self.get_item_frame(event.widget))  # type: ignore

    def remove_item(self, item_frame: tk.Frame) -> None:
        if item_frame in self.items:
            self.items.remove(item_frame)

        item_frame.destroy()
        self.save_files()

    def get_item_frame(self, widget: tk.Widget) -> tk.Widget:
        while widget and widget.master != self.inner_frame:
            widget = widget.master  # type: ignore

        return widget

    def on_drag_start(self, event: Any) -> None:
        self.drag_item = self.get_item_frame(event.widget)
        self.clicked_item = self.drag_item

        if self.drag_item:
            self.drag_item.lift()

    def on_drag_motion(self, event: Any) -> None:
        if not self.drag_item:
            return

        ToolTip.hide_all()

        y = self.inner_frame.winfo_pointery() - self.inner_frame.winfo_rooty()
        siblings = self.inner_frame.pack_slaves()

        for sibling in siblings:
            if sibling == self.drag_item:
                continue

            sy = sibling.winfo_y()
            sh = sibling.winfo_height()

            if sy <= y <= sy + sh:
                if y < sy + (sh / 2):
                    self.drag_item.pack(before=sibling)
                else:
                    self.drag_item.pack(after=sibling)

                self.dragged = True
                break

    def on_drag_stop(self, event: Any) -> None:
        if not self.dragged:
            return

        self.drag_item = None
        self.items = [w for w in self.inner_frame.pack_slaves() if w in self.items]  # type: ignore
        self.dragged = False
        self.save_files()

    def get_files(self) -> list[str]:
        return [getattr(item, "file_path", "") for item in self.items]

    def clear(self) -> None:
        for item in list(self.items):
            self.remove_item(item)
            self.update_idletasks()

        self.canvas.yview_moveto(0.0)

    def parse_drop_files(self, data: Any) -> list[str]:
        if isinstance(data, list):
            return [str(f) for f in data]

        # Match either {path with spaces} or path_without_spaces
        matches = re.findall(r"\{([^}]*)\}|(\S+)", str(data))
        return [m[0] or m[1] for m in matches if m[0] or m[1]]

    def on_drop(self, event: Any) -> str:
        paths = self.parse_drop_files(event.data)

        if not paths:
            return "break"

        if not args.drop_file_add:
            self.clear()

        for path in paths:
            self.add_file(path)

        return "break"

    def max(self) -> None:
        from .dialogs import Dialog

        dialog_id = getattr(self, "dialog_id", "")
        dialog = Dialog.get_by_id(dialog_id)

        if not dialog:
            return

        if self.is_maximized:
            self.unmaximize()
            self.is_maximized = False
        else:
            self.is_maximized = True

            dialog.root.place(
                x=0,
                y=0,
                relwidth=1.0,
                relheight=1.0,
            )

            dialog.root.grid_columnconfigure(0, weight=1)
            dialog.root.grid_rowconfigure(0, weight=1)
            dialog.main.grid_columnconfigure(0, weight=1)
            dialog.main.grid_rowconfigure(0, weight=1)
            dialog.container.grid_columnconfigure(0, weight=1)
            dialog.container.grid_rowconfigure(1, weight=1)
            dialog.top_frame.grid_columnconfigure(0, weight=1)
            dialog.top_frame.grid_rowconfigure(0, weight=1)

    def unmaximize(self) -> None:
        from .dialogs import Dialog

        dialog_id = getattr(self, "dialog_id", "")
        dialog = Dialog.get_by_id(dialog_id)

        if not dialog:
            return

        dialog.root.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            x="",
            y="",
            relwidth="",
            relheight="",
        )

        dialog.root.grid_columnconfigure(0, weight=0)
        dialog.root.grid_rowconfigure(0, weight=0)
        dialog.main.grid_columnconfigure(0, weight=0)
        dialog.main.grid_rowconfigure(0, weight=0)
        dialog.container.grid_columnconfigure(0, weight=0)
        dialog.container.grid_rowconfigure(1, weight=0)
        dialog.top_frame.grid_columnconfigure(0, weight=0)
        dialog.top_frame.grid_rowconfigure(0, weight=0)

    def save_files(self) -> None:
        from .filecontrol import filecontrol

        filecontrol.set(self.get_files())

    def paste(self) -> None:
        text = utils.get_paste().strip()

        if not text:
            return

        self.add_file(text)

    def update_theme(self) -> None:
        from .app import app

        self.configure(background=app.theme.dialog_background)
        self.canvas.configure(background=app.theme.dialog_background)
        self.inner_frame.configure(background=app.theme.dialog_background)
        bg_color = app.theme.button_background
        fg_color = app.theme.button_foreground

        for item in self.items:
            item.configure(background=bg_color)

            for child in item.winfo_children():
                if isinstance(child, tk.Label):
                    child.configure(
                        background=bg_color, foreground=fg_color, font=app.theme.font()
                    )

    def hide(self) -> None:
        from .dialogs import Dialog

        dialog_id = getattr(self, "dialog_id", "")
        dialog = Dialog.get_by_id(dialog_id)

        if dialog:
            dialog.hide()
