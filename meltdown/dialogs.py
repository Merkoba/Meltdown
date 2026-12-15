from __future__ import annotations

# Standard
import tkinter as tk
import inspect
from tkinter import ttk
from typing import Any, ClassVar, cast
from collections.abc import Callable
from PIL import Image, ImageTk
from pathlib import Path

# Modules
from .app import app
from .entrybox import EntryBox
from .buttonbox import ButtonBox
from .args import args
from .utils import utils
from .widgetutils import widgetutils

Answer = dict[str, Any]
Action = Callable[..., Any]


class Command:
    def __init__(
        self,
        text: str,
        cmd: Action,
        no_hide: bool = False,
        tooltip: str = "",
        effect: bool = False,
    ) -> None:
        self.text = text
        self.cmd = cmd
        self.no_hide = no_hide
        self.tooltip = tooltip
        self.effect = effect

    def build(self, dialog: Dialog) -> None:
        btn_list: list[Any] = []

        def generic(func: Action, event: Any) -> None:
            ans = {
                "event": event,
                "entry": Dialog.get_entry(),
                "msgbox": Dialog.get_msgbox(),
                "textbox": Dialog.get_textbox(),
                "filebox": Dialog.get_filebox(),
                "modelbox": Dialog.get_modelbox(),
                "toggles": Dialog.get_toggles(),
            }

            if not self.no_hide:
                dialog.on_hide_event = None
                dialog.hide()
            elif self.effect and btn_list:
                btn_list[0].trigger_effect()

            func(ans)

        btn = dialog.make_button(self.text, lambda e=None: generic(self.cmd, e))
        btn_list.append(btn)

        if self.tooltip:
            from .tooltips import ToolTip

            ToolTip(dialog.buttons[-1], self.tooltip)


class Commands:
    def __init__(self) -> None:
        self.items: list[Command] = []

    def add(
        self,
        text: str,
        cmd: Action,
        no_hide: bool = False,
        tooltip: str = "",
        effect: bool = False,
    ) -> None:
        command = Command(text, cmd, no_hide, tooltip, effect)
        self.items.append(command)


class Dialog:
    dialog_stack: ClassVar[list[Dialog]] = []
    hide_date: float = 0
    undim_timer: str | None = None

    @classmethod
    def current(cls) -> Dialog | None:
        return cls.dialog_stack[-1] if cls.dialog_stack else None

    @staticmethod
    def has_modal() -> bool:
        for d in Dialog.dialog_stack:
            if not getattr(d, "docked", False):
                return True

        return False

    @classmethod
    def check_all_buttons(cls) -> None:
        for dialog in cls.dialog_stack:
            dialog.layout_buttons()

    @classmethod
    def get_by_id(cls, id_: str) -> Dialog | None:
        for curr in cls.dialog_stack:
            if curr.id == id_:
                return curr

        return None

    @staticmethod
    def open() -> bool:
        return bool(Dialog.dialog_stack)

    @staticmethod
    def get_entry() -> str:
        curr = Dialog.current()

        if curr and curr.entry:
            return curr.entry.get()

        return ""

    @staticmethod
    def get_msgbox() -> str:
        curr = Dialog.current()

        if curr and curr.msgbox:
            return curr.msgbox.get("1.0", tk.END)

        return ""

    @staticmethod
    def get_textbox() -> str:
        curr = Dialog.current()

        if curr and curr.textbox:
            return str(curr.textbox.get("1.0", tk.END))  # type: ignore

        return ""

    @staticmethod
    def set_textbox(text: str) -> None:
        curr = Dialog.current()

        if curr and curr.textbox:
            if hasattr(curr.textbox, "set_text"):
                cast(Any, curr.textbox).set_text(text)

    @staticmethod
    def set_title(text: str) -> None:
        curr = Dialog.current()

        if curr and hasattr(curr, "text_label"):
            curr.text_label.configure(text=text)

    @staticmethod
    def get_toggles() -> dict[str, bool]:
        curr = Dialog.current()

        if curr and curr.toggles:
            return {name: var.get() for name, var in curr.toggles.items()}

        return {}

    @staticmethod
    def get_filebox() -> list[str]:
        curr = Dialog.current()
        if curr and curr.filebox:
            return curr.filebox.get_files()  # type: ignore

        return []

    @staticmethod
    def get_modelbox() -> list[str]:
        curr = Dialog.current()
        if curr and curr.modelbox:
            return curr.modelbox.get_models()  # type: ignore

        return []

    @staticmethod
    def update_font(id_: str, font: tuple[str, int, str]) -> None:
        dialog = Dialog.get_by_id(id_)

        if dialog and dialog.textbox:
            dialog.textbox.configure(font=font)  # type: ignore

    @staticmethod
    def show_dialog(
        text: str = "",
        commands: Commands | None = None,
        image: Path | None = None,
        use_entry: bool = False,
        entry_mode: str = "normal",
        value: str = "",
        top_frame: bool = False,
        image_width: int = 270,
        msgbox: str | None = None,
        toggles: dict[str, Any] | None = None,
        on_hide: Action | None = None,
        vertical_buttons: bool = False,
        docked: bool = False,
        id_: str = "",
        subtitle: str = "",
    ) -> None:
        from .menus import Menu

        if use_entry or msgbox:
            top_frame = True

        dialog = Dialog(
            text,
            top_frame=top_frame,
            on_hide=on_hide,
            vertical_buttons=vertical_buttons,
            docked=docked,
            id_=id_,
        )

        # ------

        # Plain text shown in the body, right below the title bar
        if subtitle:
            dialog.subtitle_label = tk.Label(
                dialog.container,
                text=subtitle,
                font=app.theme.font(),
                background=app.theme.dialog_background,
                foreground=app.theme.dialog_foreground,
            )

            dialog.subtitle_label.grid(row=0, column=0)

        # ------

        if image:
            with Image.open(image) as img_file:
                width, height = img_file.size
                new_width = image_width
                new_height = int(new_width * height / width)
                img = img_file.resize((new_width, new_height))

            photo = ImageTk.PhotoImage(img)
            label = tk.Label(dialog.image_frame, image=photo)
            label.mlt_image = photo  # type: ignore
            label.pack(side=tk.LEFT, padx=0, pady=8)

        # ------

        if use_entry:
            dialog.entry = EntryBox(
                dialog.top_frame,
                font=app.theme.font(),
                width=app.theme.input_width,
                justify="center",
                style="Dialog.TEntry",
                mode=entry_mode,
            )

            if value:
                dialog.entry.insert(0, value)

            def copy(text: str | None = None) -> None:
                if not dialog.entry:
                    return

                if not text:
                    text = dialog.entry.get()

                if not text:
                    return

                utils.copy(text)
                dialog.entry.focus_set()

            def paste() -> None:
                if not dialog.entry:
                    return

                utils.paste(dialog.entry)
                dialog.entry.focus_set()

            def clear() -> None:
                if not dialog.entry:
                    return

                dialog.entry.clear()

            def on_right_click(event: Any) -> None:
                if not dialog.entry:
                    return

                menu = Menu()
                text = dialog.entry.get()
                selected = dialog.entry.get_selected()

                if text:
                    menu.add(
                        text=app.lang("ctx_copy"), command=lambda e: copy(selected)
                    )

                menu.add(text=app.lang("ctx_paste"), command=lambda e: paste())

                if text:
                    menu.add(text=app.lang("ctx_clear"), command=lambda e: clear())

                menu.show(event)

            dialog.entry.bind("<Return>", lambda e: dialog.enter())
            dialog.entry.bind("<Escape>", lambda e: dialog.hide())
            dialog.entry.bind("<Button-3>", lambda e: on_right_click(e))
            dialog.entry.pack(padx=3, pady=3, expand=True, fill=tk.X)

        # ------

        if msgbox:
            mbox_scrollbar_y = ttk.Scrollbar(
                dialog.top_frame, orient=tk.VERTICAL, style="Dialog.Vertical.TScrollbar"
            )

            dialog.msgbox = tk.Text(dialog.top_frame)
            dialog.msgbox.insert("1.0", msgbox)

            dialog.msgbox.configure(
                state="disabled", wrap=tk.WORD, font=app.theme.font()
            )

            dialog.msgbox.configure(
                height=app.theme.msgbox_height, width=app.theme.msgbox_width
            )

            dialog.msgbox.configure(background=app.theme.textbox_background)
            dialog.msgbox.configure(foreground=app.theme.textbox_foreground)
            dialog.msgbox.configure(borderwidth=0)
            dialog.msgbox.configure(padx=app.theme.textbox_padx)
            dialog.msgbox.configure(pady=app.theme.textbox_pady)
            dialog.msgbox.configure(highlightthickness=app.theme.textbox_border_width)
            dialog.msgbox.configure(highlightbackground=app.theme.textbox_border_color)
            dialog.msgbox.configure(highlightcolor=app.theme.textbox_border_focus_color)
            dialog.msgbox.configure(yscrollcommand=mbox_scrollbar_y.set)
            mbox_scrollbar_y.configure(command=dialog.msgbox.yview)
            mbox_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
            dialog.msgbox.pack(padx=3, pady=3)

        if toggles:
            from .tooltips import ToolTip

            dialog.toggles = {}
            dialog.toggle_cmds = []

            for i, (t_name, t_val) in enumerate(toggles.items()):
                requires = ""

                if isinstance(t_val, tuple):
                    val = t_val[0]
                    tip = t_val[1] if len(t_val) > 1 else ""

                    if len(t_val) > 2:
                        requires = t_val[2]
                else:
                    val = t_val
                    tip = ""

                var = tk.BooleanVar(value=val)
                dialog.toggles[t_name] = var

                class ToggleCmd:
                    def __init__(self, v: tk.BooleanVar, n: str, req: str):
                        self.v = v
                        self.n = n
                        self.requires = req
                        self.btn: Any = None
                        self.disabled = False

                    def update(self) -> None:
                        if not self.btn:
                            return

                        if self.disabled:
                            self.btn.set_background(app.theme.dialog_background)

                            self.btn.configure(
                                highlightbackground=app.theme.dialog_border,
                                highlightcolor=app.theme.dialog_border,
                            )

                            self.btn.label.configure(foreground=app.theme.dialog_border)
                            self.btn.on_enter = lambda: None
                            self.btn.on_leave = lambda: None
                            return

                        if self.v.get():
                            self.btn.set_background(app.theme.button_background)

                            self.btn.configure(
                                highlightbackground=app.theme.button_background,
                                highlightcolor=app.theme.button_background,
                            )

                            self.btn.label.configure(
                                foreground=app.theme.button_foreground
                            )

                            def on_enter_active() -> None:
                                self.btn.activate()

                            def on_leave_active() -> None:
                                self.btn.deactivate()

                            self.btn.on_enter = on_enter_active
                            self.btn.on_leave = on_leave_active
                        else:
                            self.btn.set_background(app.theme.dialog_background)

                            self.btn.configure(
                                highlightbackground=app.theme.dialog_border,
                                highlightcolor=app.theme.dialog_border,
                            )

                            self.btn.label.configure(
                                foreground=app.theme.dialog_foreground
                            )

                            def on_enter_inactive() -> None:
                                self.btn.set_background(app.theme.dialog_top_frame)

                            def on_leave_inactive() -> None:
                                self.btn.set_background(app.theme.dialog_background)

                            self.btn.on_enter = on_enter_inactive
                            self.btn.on_leave = on_leave_inactive

                    def __call__(self, e: Any = None) -> None:
                        if self.disabled:
                            return

                        self.v.set(not self.v.get())
                        self.update()
                        dialog.root.focus_set()

                toggle_cmd = ToggleCmd(var, t_name, requires)
                btn_text = t_name

                btn = widgetutils.get_button(
                    dialog.toggles_frame, btn_text, command=toggle_cmd
                )

                btn.configure(highlightthickness=2)
                toggle_cmd.btn = btn
                toggle_cmd.update()
                dialog.toggle_cmds.append(toggle_cmd)

                if tip:
                    ToolTip(btn, tip)

                btn.grid(row=0, column=i, padx=6, pady=8)

            cmds_by_name = {t.n: t for t in dialog.toggle_cmds}

            for tc in dialog.toggle_cmds:
                if not tc.requires:
                    continue

                req = cmds_by_name.get(tc.requires)

                if not req:
                    continue

                def make_watcher(dep: Any, parent: Any) -> Callable[..., Any]:
                    def update_dependent(*a: Any) -> None:
                        dep.disabled = not parent.v.get()
                        dep.update()

                    return update_dependent

                watcher = make_watcher(tc, req)
                watcher()
                req.v.trace_add("write", watcher)

        dialog.build_commands(dialog, commands)
        dialog.show()
        app.update()

        def focus() -> None:
            if dialog.entry:
                dialog.entry.focus_end()

        if dialog.entry:
            app.root.after(0, focus)

    @staticmethod
    def show_confirm(
        text: str,
        cmd_ok: Action | None = None,
        cmd_cancel: Action | None = None,
    ) -> None:
        def ok(ans: Answer) -> None:
            if cmd_ok:
                cmd_ok()

        def cancel(ans: Answer) -> None:
            if cmd_cancel:
                cmd_cancel()

        cmds = Commands()
        cmds.add(app.lang("cmd_cancel"), cancel)
        cmds.add(app.lang("cmd_ok"), ok)
        Dialog.show_dialog(text, cmds)

    @staticmethod
    def show_message(
        text: str,
        copy_text: str | None = None,
        cmd_ok: Action | None = None,
        on_hide: Action | None = None,
    ) -> None:
        def ok(ans: Answer) -> None:
            if cmd_ok:
                cmd_ok(ans)

        def copy(ans: Answer) -> None:
            ctext = copy_text or text
            utils.copy(ctext)

        cmds = Commands()
        cmds.add(app.lang("cmd_copy"), copy, True, effect=True)
        cmds.add(app.lang("cmd_ok"), ok)
        Dialog.show_dialog(text, cmds, on_hide=on_hide)

    @staticmethod
    def show_msgbox(
        title: str,
        text: str,
        commands: Commands | None = None,
        cmd_ok: Action | None = None,
        on_hide: Action | None = None,
    ) -> None:
        def ok(ans: Answer) -> None:
            if cmd_ok:
                cmd_ok(ans)

        def copy(ans: Answer) -> None:
            utils.copy(ans["msgbox"])

        cmds = Commands()

        if commands:
            cmds.items.extend(commands.items)

        cmds.add(app.lang("cmd_copy"), copy, True, effect=True)
        cmds.add(app.lang("cmd_ok"), ok)
        Dialog.show_dialog(title, commands=cmds, msgbox=text, on_hide=on_hide)

    @staticmethod
    def show_input(
        text: str,
        cmd_ok: Action,
        cmd_cancel: Action | None = None,
        value: str = "",
        mode: str = "normal",
        commands: Commands | None = None,
        on_hide: Action | None = None,
    ) -> None:
        def ok(ans: Answer) -> None:
            cmd_ok(ans["entry"])

        def cancel(ans: Answer) -> None:
            if cmd_cancel:
                cmd_cancel(None)

        def reveal(ans: Answer) -> None:
            curr = Dialog.current()

            if not curr:
                return

            if not curr.entry:
                return

            curr.entry.reveal()
            curr.entry.focus_start()

        cmds = Commands()

        if commands:
            cmds.items.extend(commands.items)

        if mode == "password":
            cmds.add(app.lang("cmd_cancel"), cancel)
            cmds.add(app.lang("cmd_reveal"), reveal, True)
            cmds.add(app.lang("cmd_ok"), ok)
        else:
            cmds.add(app.lang("cmd_cancel"), cancel)
            cmds.add(app.lang("cmd_ok"), ok)

        Dialog.show_dialog(
            text,
            cmds,
            use_entry=True,
            entry_mode=mode,
            value=value,
            on_hide=on_hide,
        )

    @staticmethod
    def show_textbox(
        id_: str,
        text: str,
        cmd_ok: Action,
        cmd_cancel: Action | None = None,
        value: str = "",
        start_maximized: bool = False,
        on_right_click: Action | None = None,
        ok_label: str = app.lang("cmd_ok"),
        commands: Commands | None = None,
        show_cancel: bool = True,
        spellcheck: bool = True,
        on_hide: Action | None = None,
        font: tuple[str, int, str] | None = None,
        on_wheel_up: Action | None = None,
        on_wheel_down: Action | None = None,
        on_ctrl_plus: Action | None = None,
        on_ctrl_minus: Action | None = None,
        on_ctrl_zero: Action | None = None,
        border: bool = True,
    ) -> None:
        from .textbox import TextBox

        if Dialog.open():
            for curr in Dialog.dialog_stack:
                if curr.id == id_:
                    if curr.textbox:
                        curr.textbox.focus_set()

                    return

        dialog = Dialog(text, top_frame=True, id_=id_, on_hide=on_hide)

        textbox = TextBox(
            dialog,
            text=text,
            cmd_ok=cmd_ok,
            cmd_cancel=cmd_cancel,
            on_right_click=on_right_click,
            spellcheck=spellcheck,
            commands=commands,
            show_cancel=show_cancel,
            ok_label=ok_label,
            font=font,
            on_wheel_up=on_wheel_up,
            on_wheel_down=on_wheel_down,
            on_ctrl_plus=on_ctrl_plus,
            on_ctrl_minus=on_ctrl_minus,
            on_ctrl_zero=on_ctrl_zero,
            border=border,
        )

        def do_max() -> None:
            textbox.max()

        dialog.build_commands(dialog, commands)
        dialog.make_button(app.lang("cmd_max"), lambda: do_max())

        if show_cancel:
            dialog.make_button(app.lang("cmd_cancel"), textbox.cancel)

        dialog.make_button(ok_label, textbox.ok, alt_cmd=textbox.ok_alt)
        dialog.show()
        dialog.highlight_no_button()
        textbox.insert_text(value)
        textbox.focus_set()
        dialog.textbox = textbox

        if start_maximized:
            textbox.max()

    @staticmethod
    def show_filebox(
        id_: str,
        text: str,
        files: list[str] | None = None,
        commands: Commands | None = None,
        start_maximized: bool = False,
    ) -> Dialog | None:
        from .filebox import FileBox

        if Dialog.open():
            for curr in Dialog.dialog_stack:
                if curr.id == id_:
                    if curr.filebox:
                        curr.focus()

                    return None

        dialog = Dialog(text, top_frame=True, id_=id_)
        filebox = FileBox(dialog.top_frame)
        filebox.dialog_id = id_  # type: ignore
        filebox.dialog_text = text  # type: ignore
        filebox.dialog_commands = commands  # type: ignore
        filebox.pack(padx=3, pady=3, expand=True, fill=tk.BOTH)

        if files:
            for f in files:
                filebox.add_file(f)

        dialog.filebox = filebox

        def do_max() -> None:
            filebox.max()

        dialog.build_commands(dialog, commands)
        dialog.make_button(app.lang("cmd_max"), lambda: do_max())
        dialog.make_button(app.lang("cmd_ok"), lambda: dialog.hide())
        dialog.show()
        dialog.highlight_no_button()

        if start_maximized:
            filebox.max()

        return dialog

    @staticmethod
    def show_modelbox(
        id_: str,
        text: str,
        models: list[str] | None = None,
        commands: Commands | None = None,
        start_maximized: bool = False,
        auto_run_command: int = 0,
    ) -> Dialog | None:
        from .modelbox import ModelBox

        if Dialog.open():
            for curr in Dialog.dialog_stack:
                if curr.id == id_:
                    if curr.modelbox:
                        curr.focus()

                    return None

        dialog = Dialog(text, top_frame=True, id_=id_)
        modelbox = ModelBox(dialog.top_frame)
        modelbox.dialog_id = id_  # type: ignore
        modelbox.dialog_text = text  # type: ignore
        modelbox.dialog_commands = commands  # type: ignore
        modelbox.pack(padx=3, pady=3, expand=True, fill=tk.BOTH)

        if models:
            for m in models:
                modelbox.add_model(m, append=True, save=False)

        dialog.modelbox = modelbox

        def do_max() -> None:
            modelbox.max()

        dialog.build_commands(dialog, commands)
        dialog.make_button(app.lang("cmd_max"), lambda: do_max())
        dialog.make_button(app.lang("cmd_ok"), lambda: dialog.hide())
        dialog.show()
        dialog.highlight_no_button()

        if start_maximized:
            modelbox.max()

        if auto_run_command:
            button_index = auto_run_command - 1

            if 0 <= button_index < len(dialog.buttons):
                command = dialog.buttons[button_index].command

                if command:
                    dialog.run_button_command(command)

        return dialog

    @staticmethod
    def hide_all() -> None:
        for dialog in list(Dialog.dialog_stack):
            if not getattr(dialog, "docked", False):
                dialog.hide()

    @staticmethod
    def focus_all() -> None:
        if Dialog.dialog_stack:
            Dialog.dialog_stack[-1].focus()

    def __init__(
        self,
        text: str,
        top_frame: bool = False,
        id_: str = "",
        on_hide: Action | None = None,
        vertical_buttons: bool = False,
        docked: bool = False,
    ) -> None:
        self.id = id_
        self.on_hide_event = on_hide
        self.force_vertical = vertical_buttons
        self.vertical_buttons = vertical_buttons
        self.docked = docked
        self.buttons: list[ButtonBox] = []
        self.toggles: dict[str, tk.BooleanVar] | None = None
        self.toggle_cmds: list[Any] | None = None
        self.commands: Commands | None = None
        self.max_buttons = 8
        self.make(text, with_top_frame=top_frame)
        self.highlighted = False
        self.hiding = False
        self.current_button: int | None = None
        self.entry: EntryBox | None = None
        self.msgbox: tk.Text | None = None
        self.subtitle_label: tk.Label | None = None
        self.textbox: tk.Widget | None = None
        self.filebox: tk.Widget | None = None
        self.modelbox: tk.Widget | None = None
        self.root.bind("<Left>", lambda e: self.left())
        self.root.bind("<Right>", lambda e: self.right())
        self.root.bind("<Up>", lambda e: self.left())
        self.root.bind("<Down>", lambda e: self.right())
        self.root.bind("<Return>", lambda e: self.enter())

        if Dialog.dialog_stack:
            try:
                Dialog.dialog_stack[-1].root.grab_release()
            except tk.TclError:
                pass

        Dialog.dialog_stack.append(self)

        def on_click(e: Any) -> None:
            if Dialog.current() != self:
                return

            from .menus import Menu

            if Menu.current_menu:
                return

            try:
                x, y = e.x_root, e.y_root
                x1 = self.root.winfo_rootx()
                y1 = self.root.winfo_rooty()
                x2 = x1 + self.root.winfo_width()
                y2 = y1 + self.root.winfo_height()

                if not (x1 <= x <= x2 and y1 <= y <= y2):
                    self.hide()
            except tk.TclError:
                pass

        self.click_bind_id = ""

        if not getattr(self, "docked", False):
            self.click_bind_id = app.root.bind("<ButtonPress-1>", on_click, add="+")

    @classmethod
    def update_all_themes(cls) -> None:
        for dialog in cls.dialog_stack:
            dialog.update_theme()

    def update_theme(self) -> None:
        background = app.theme.dialog_background
        foreground = app.theme.dialog_foreground
        border = app.theme.dialog_border
        self.root.configure(background=border)
        self.main.configure(background=background)
        self.container.configure(background=background)

        self.text_label.configure(
            background=border,
            foreground=utils.get_text_color(border),
            font=app.theme.font("dialog_title"),
        )

        if hasattr(self, "header_frame"):
            self.header_frame.configure(background=border)

        if hasattr(self, "close_btn"):
            self.close_btn.update_theme()

        if self.subtitle_label:
            self.subtitle_label.configure(
                background=background, foreground=foreground, font=app.theme.font()
            )

        if hasattr(self, "top_frame"):
            self.top_frame.configure(background=app.theme.dialog_top_frame)

        self.image_frame.configure(background=background)
        self.toggles_frame.configure(background=background)
        self.buttons_frame.configure(background=background)

        if self.msgbox:
            self.msgbox.configure(
                background=app.theme.textbox_background,
                foreground=app.theme.textbox_foreground,
                font=app.theme.font(),
                highlightthickness=app.theme.textbox_border_width,
                highlightbackground=app.theme.textbox_border_color,
                highlightcolor=app.theme.textbox_border_focus_color,
            )

        if getattr(self, "toggle_cmds", None):
            if self.toggle_cmds:
                for cmd in self.toggle_cmds:
                    cmd.update()

    def make(self, text: str, with_top_frame: bool = False) -> None:
        from .menus import Menu

        background = app.theme.dialog_background
        border = app.theme.dialog_border

        if getattr(self, "docked", False):
            from .display import display

            out = display.get_current_output()
            parent = out.parent.master if out else app.main_frame
            self.root = tk.Frame(parent, background=border, cursor="arrow")
            self.root.grid_columnconfigure(0, weight=1)
        else:
            self.root = tk.Frame(app.main_frame, background=border, cursor="arrow")

        self.main = tk.Frame(self.root, background=background, cursor="arrow")

        if getattr(self, "docked", False):
            bwidth = app.theme.dialog_border_width_dock
        else:
            bwidth = app.theme.dialog_border_width

        self.main.grid(row=0, column=0, padx=bwidth, pady=bwidth, sticky="nsew")

        if getattr(self, "docked", False):
            self.main.grid_columnconfigure(0, weight=1)

        self.root.lift()

        self.container = tk.Frame(
            self.main,
            padx=app.theme.dialog_padx,
            pady=app.theme.dialog_pady,
            background=background,
            cursor="arrow",
        )

        self.container.grid(row=1, column=0, sticky="nsew")

        # Let the content use the full width, so it stays centered under a wider title
        self.container.grid_columnconfigure(0, weight=1)

        # The title sits on a bar that spans the whole dialog and continues the border
        self.header_frame = tk.Frame(self.main, background=border, cursor="arrow")

        self.header_frame.grid(row=0, column=0, sticky="ew")
        self.header_frame.grid_columnconfigure(0, uniform="sides")
        self.header_frame.grid_columnconfigure(1, weight=1)
        self.header_frame.grid_columnconfigure(2, uniform="sides")

        self.text_label = tk.Label(
            self.header_frame, text=text, font=app.theme.font("dialog_title")
        )

        self.text_label.configure(
            wraplength=500,
            background=border,
            foreground=utils.get_text_color(border),
            padx=app.theme.dialog_padx,
            pady=app.theme.dialog_title_pady,
        )

        def on_label_configure(e: Any) -> None:
            if e.width > 100:
                self.text_label.configure(wraplength=e.width)

        self.text_label.bind("<Configure>", on_label_configure, add="+")
        self.text_label.grid(row=0, column=1, sticky="nsew")

        if getattr(self, "docked", False):
            from .buttonbox import ButtonBox

            self.close_btn = ButtonBox(
                self.header_frame, text="×", command=self.hide, style="alt"
            )

            self.close_btn.grid(row=0, column=2, sticky="ne")

        if with_top_frame:
            self.top_frame = tk.Frame(self.container, cursor="arrow")
            self.top_frame.grid(row=1, column=0, sticky="nsew")
            self.top_frame.configure(background=app.theme.dialog_top_frame)

        self.image_frame = tk.Frame(
            self.container, background=background, cursor="arrow"
        )

        self.image_frame.grid(row=2, column=0)

        self.toggles_frame = tk.Frame(
            self.container, background=background, cursor="arrow"
        )

        self.toggles_frame.grid(row=3, column=0)

        self.buttons_frame = tk.Frame(
            self.container, background=background, cursor="arrow"
        )

        self.buttons_frame.grid(row=4, column=0)

        def bind(widget: tk.Widget | tk.Toplevel) -> None:
            widget.bind("<Escape>", lambda e: self.hide(), add="+")
            widget.bind("<ButtonPress-1>", lambda e: Menu.hide_all(), add="+")

            for child in widget.winfo_children():
                bind(child)

        bind(self.root)

    def show(self) -> None:
        self.layout_buttons()
        self.root.update_idletasks()

        if getattr(self, "docked", False):
            self.root.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        else:
            self.root.place(relx=0.5, rely=0.5, anchor="center")

        self.root.lift()
        self.root.focus_set()

        if Dialog.undim_timer:
            try:
                app.root.after_cancel(Dialog.undim_timer)
            except Exception:
                pass
            Dialog.undim_timer = None

        if not getattr(self, "docked", False):
            non_docked = [
                d for d in Dialog.dialog_stack if not getattr(d, "docked", False)
            ]

            if len(non_docked) == 1:
                from .display import display

                out = display.get_current_output()

                if out and args.dim:
                    out.dim()

            self.do_grab()

    def do_grab(self) -> None:
        if not self.root.winfo_exists():
            return
        try:
            self.root.grab_set()
        except tk.TclError:
            self.root.after(10, self.do_grab)

    def hide(self) -> None:
        from .tooltips import ToolTip
        from .keyboard import keyboard
        from .display import display
        from .menus import Menu

        if Menu.current_menu:
            return

        if self.hiding:
            return

        self.hiding = True

        if getattr(self, "on_hide_event", None):
            self.on_hide_event()  # type: ignore
            self.on_hide_event = None

        ToolTip.block()

        if self.click_bind_id:
            app.root.unbind("<ButtonPress-1>", self.click_bind_id)
            self.click_bind_id = ""

        try:
            self.root.grab_release()
        except tk.TclError:
            pass

        try:
            self.root.destroy()
        except tk.TclError:
            pass

        if self in Dialog.dialog_stack:
            Dialog.dialog_stack.remove(self)

        non_docked = [d for d in Dialog.dialog_stack if not getattr(d, "docked", False)]

        if not non_docked:
            out = display.get_current_output()

            if out:
                if Dialog.undim_timer:
                    try:
                        app.root.after_cancel(Dialog.undim_timer)
                    except Exception:
                        pass

                def do_undim() -> None:
                    Dialog.undim_timer = None

                    curr_non_docked = [
                        d
                        for d in Dialog.dialog_stack
                        if not getattr(d, "docked", False)
                    ]

                    if not curr_non_docked:
                        try:
                            out.undim()
                        except Exception:
                            pass

                        try:
                            out.on_motion()
                        except Exception:
                            pass

                Dialog.undim_timer = app.root.after(50, do_undim)

        if Dialog.dialog_stack:
            top = Dialog.dialog_stack[-1]

            if not getattr(top, "docked", False):
                top.do_grab()

            if top.textbox:
                try:
                    top.textbox.focus_set()
                except tk.TclError:
                    pass
            elif top.filebox or top.modelbox:
                top.focus()
            elif top.entry:
                top.entry.focus_end()
            else:
                top.focus()
        else:
            keyboard.block()

        Dialog.hide_date = utils.now()

    def run_button_command(self, command: Action, event: Any = None) -> None:
        try:
            has_parameters = bool(inspect.signature(command).parameters)
        except (TypeError, ValueError):
            has_parameters = False

        if has_parameters:
            command(event)
        else:
            command()

    def layout_buttons(self) -> None:
        if not self.buttons:
            return

        width = app.root.winfo_width()

        if width < 100:
            width = args.width if args.width > 0 else app.theme.width

        if getattr(self, "force_vertical", False):
            self.vertical_buttons = True
        else:
            max_chars = max((width - 100) / 10, 1)
            total_len = sum(len(btn.get_text()) for btn in self.buttons)
            max_len = max((len(btn.get_text()) for btn in self.buttons), default=0)

            if total_len > max_chars or max_len > max_chars / 2:
                self.vertical_buttons = True
            else:
                self.vertical_buttons = False

        for btn in self.buttons:
            btn.grid_forget()

        for i in range(5):
            self.buttons_frame.grid_columnconfigure(i, weight=0)

        num_cmds = len(self.buttons)
        div = 3

        for num, button in enumerate(self.buttons):
            if self.vertical_buttons:
                row = num
                column = 0
                self.buttons_frame.grid_columnconfigure(0, weight=1)
                button.grid(row=row, column=column, padx=6, pady=4, sticky="ew")
            elif num_cmds > self.max_buttons:
                row = num // div
                column = num % div
                button.grid(row=row, column=column, padx=6, pady=8)
            else:
                row = 0
                column = num
                button.grid(row=row, column=column, padx=6, pady=8)

    def make_button(
        self,
        text: str,
        command: Action,
        alt_cmd: Action | None = None,
    ) -> ButtonBox:
        button = widgetutils.get_button(
            self.buttons_frame, text, command, wraplength=500
        )

        if alt_cmd:
            button.set_bind("<Button-2>", alt_cmd)

        num = len(self.buttons)
        self.buttons.append(button)
        self.root.bind(str(num + 1), lambda e: self.run_button_command(command, e))
        return button

    def left(self) -> None:
        if not len(self.buttons):
            return

        if (self.current_button is None) or (self.current_button < 0):
            new_index = len(self.buttons) - 1
        elif self.current_button > 0:
            new_index = self.current_button - 1
        elif args.wrap_menus:
            new_index = len(self.buttons) - 1
        else:
            return

        self.highlight_button(new_index)

    def right(self) -> None:
        if not len(self.buttons):
            return

        if self.current_button is None or self.current_button < 0:
            new_index = 0
        elif self.current_button < len(self.buttons) - 1:
            new_index = self.current_button + 1
        elif args.wrap_menus:
            new_index = 0
        else:
            return

        self.highlight_button(new_index)

    def highlight_button(self, index: int) -> None:
        self.current_button = index

        for i, button in enumerate(self.buttons):
            if i == index:
                button.set_style("highlight")
            else:
                button.set_style("normal")

        self.highlighted = True

    def highlight_last_button(self) -> None:
        self.highlight_button(len(self.buttons) - 1)

    def highlight_no_button(self) -> None:
        for button in self.buttons:
            button.set_style("normal")

        self.current_button = -1
        self.highlighted = False

    def enter(self) -> None:
        if (self.current_button is not None) and (self.current_button >= 0):
            button = self.buttons[self.current_button]

            if button and button.command:
                button.command()
        elif self.buttons:
            button = self.buttons[-1]

            if button and button.command:
                button.command()

    def focus(self) -> None:
        self.root.focus_set()

    def build_commands(self, dialog: Dialog, commands: Commands | None) -> None:
        dialog.commands = commands or None

        if commands:
            for cmd in commands.items:
                cmd.build(dialog)

        if commands:
            if dialog.entry:
                dialog.highlight_no_button()
            else:
                dialog.highlight_last_button()
