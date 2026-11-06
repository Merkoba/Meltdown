from __future__ import annotations

# Standard
import threading
import tkinter as tk
from tkinter import ttk
from typing import Any

# Libraries
from tkinterdnd2 import DND_TEXT, DND_FILES  # type: ignore

# Modules
from .app import app
from .tooltips import ToolTip
from .commands import commands
from .config import config
from .args import args
from .paths import paths
from .dialogs import Dialog, Commands
from .utils import utils
from .files import files as filesctrl
from .menus import Menu
from .widgetutils import widgetutils
from .variables import variables
from .filecontrol import filecontrol
from .framedata import FrameData
from .spellcheck import spellcheck
from .textinput import TextInput
from .fragments import fragments


class InputBox(TextInput):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        super().__init__(master, undo=False, wrap=tk.WORD, height=2, **kwargs)

        self.key = ""
        self.placeholder = ""
        self.placeholder_extra: list[str] = []
        self.placeholder_active = False
        self.focused = False
        self.click_x = 0
        self.click_y = 0
        self.configure(font=app.theme.font("input"))
        self.configure(background=app.theme.entry_background)
        self.configure(foreground=app.theme.entry_foreground)
        self.configure(insertbackground=app.theme.entry_insert)

        self.configure(
            selectbackground=app.theme.entry_selection_background,
            selectforeground=app.theme.entry_selection_foreground,
            inactiveselectbackground=app.theme.entry_selection_background,
        )

        self.configure(borderwidth=app.theme.entry_border_width, highlightthickness=0)
        self.configure(highlightbackground=app.theme.entry_background)
        self.configure(highlightcolor=app.theme.entry_background)
        self.bind("<KeyPress-Return>", self.on_enter)
        self.bind("<Shift-KeyPress-Return>", self.on_shift_enter)
        self.bind("<Control-KeyPress-Return>", self.on_ctrl_enter)
        self.bind("<Control-Shift-KeyPress-Return>", self.on_ctrl_shift_enter)
        self.bind("<KeyRelease-Return>", self.just_break)
        self.bind("<Shift-KeyRelease-Return>", self.just_break)
        self.bind("<Control-KeyRelease-Return>", self.just_break)
        self.bind("<Control-Shift-KeyRelease-Return>", self.just_break)
        self.bind("<KeyRelease>", lambda e: self.on_key_release(e))
        self.bind("<Button-1>", lambda e: self.on_click_custom(e))
        self.bind("<Double-Button-1>", lambda e: self.on_double_click(e))
        self.bind("<B1-Motion>", lambda e: self.on_drag_custom(e))
        self.bind("<ButtonRelease-1>", lambda e: self.on_button_release(e))
        self.bind("<FocusIn>", lambda e: self.on_focus_in())
        self.bind("<FocusOut>", lambda e: self.on_focus_change("out"))
        self.bind("<Map>", lambda e: self.spellcheck())
        self.bind("<Control-KeyPress-a>", lambda e: self.select_all())
        self.bind("<Control-KeyPress-v>", lambda e: self.paste())
        self.bind("<Control-KeyPress-V>", lambda e: self.paste())
        self.bind("<Button-2>", lambda e: self.on_middle_click())
        self.bind("<Control-Button-4>", lambda e: self.on_increase_font())
        self.bind("<Control-Button-5>", lambda e: self.on_decrease_font())

        self.bind(
            "<ButtonRelease-2>", lambda e: self.after_idle(self.on_middle_click_release)
        )

        self.bind("<Up>", lambda e: self.on_up_arrow(e))
        self.bind("<Down>", lambda e: self.on_down_arrow(e))

        if args.drag_and_drop:
            self.drop_target_register(DND_TEXT, DND_FILES)  # type: ignore
            self.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

    def on_double_click(self, event: Any) -> str:
        idx = self.index(f"@{event.x},{event.y}")
        dline = self.dlineinfo(idx)

        if dline:
            x, _y, w, _h, _baseline = dline

            if event.x > x + w:
                return "break"

        return ""

    def on_increase_font(self) -> str:
        from .inputcontrol import inputcontrol

        if not args.display_wheel:
            return ""

        inputcontrol.increase_font()
        return "break"

    def on_decrease_font(self) -> str:
        from .inputcontrol import inputcontrol

        if not args.display_wheel:
            return ""

        inputcontrol.decrease_font()
        return "break"

    def on_up_arrow(self, event: Any) -> str:
        if args.arrow_mode != "history":
            return ""

        total_lines = self.count("1.0", "end-1c", "displaylines")
        is_single_line = not total_lines or total_lines[0] == 0

        if is_single_line:
            from .inputcontrol import inputcontrol

            inputcontrol.history_up()
            return "break"
        if self.compare(tk.INSERT, "==", "1.0"):
            from .inputcontrol import inputcontrol

            inputcontrol.history_up()
            return "break"

        res = self.count("1.0", tk.INSERT, "displaylines")

        if not res or res[0] == 0:
            self.mark_set(tk.INSERT, "1.0")
            self.see(tk.INSERT)
            return "break"

        return ""

    def on_down_arrow(self, event: Any) -> str:
        if args.arrow_mode != "history":
            return ""

        total_lines = self.count("1.0", "end-1c", "displaylines")
        is_single_line = not total_lines or total_lines[0] == 0

        if is_single_line:
            from .inputcontrol import inputcontrol

            inputcontrol.history_down()
            return "break"
        if self.compare(tk.INSERT, "==", "end-1c"):
            from .inputcontrol import inputcontrol

            inputcontrol.history_down()
            return "break"

        res = self.count(tk.INSERT, "end-1c", "displaylines")

        if not res or res[0] == 0:
            self.mark_set(tk.INSERT, "end-1c")
            self.see(tk.INSERT)
            return "break"

        return ""

    def on_middle_click(self) -> None:
        if self.placeholder_active:
            self.disable_placeholder()

    def on_middle_click_release(self) -> None:
        self.check_placeholder()

        if not self.placeholder_active:
            self.spellcheck()
            self.changes.on_change()

        app.update_input()

    def on_key_release(self, event: Any) -> None:
        from .keyboard import keyboard

        self.check_placeholder()

        if not self.placeholder_active:
            self.spellcheck()

        app.update_input()

        if not keyboard.ctrl:
            if not self.placeholder_active:
                self.changes.on_change()

    def on_button_release(self, event: Any) -> None:
        selected = self.get_selected_text()

        if selected and not selected.strip():
            self.deselect_all()

    def on_click(self) -> None:
        from .display import display

        app.hide_all()

        if args.deselect_on_input_click:
            output = display.get_current_output()

            if output:
                output.deselect_all()

    def on_click_custom(self, event: Any) -> None:
        self.click_x = event.x
        self.click_y = event.y
        self.mark_set("sel_anchor", f"@{event.x},{event.y}")
        self.on_click()

    def on_drag_custom(self, event: Any) -> str:
        if Menu.hide_date > 0:
            if (utils.now() - Menu.hide_date) < args.highlight_protection:
                return "break"

        if Dialog.current():
            return "break"

        if Dialog.hide_date > 0:
            if (utils.now() - Dialog.hide_date) < args.highlight_protection:
                return "break"

        if not self.tag_ranges("sel"):
            dx = abs(event.x - self.click_x)
            dy = abs(event.y - self.click_y)

            if (dx < args.highlight_threshold) and (dy < args.highlight_threshold):
                return "break"

        if event.y < 0:
            self.yview_scroll(-1, "units")
        elif event.y > self.winfo_height():
            self.yview_scroll(1, "units")

        return ""

    def smart_space(self) -> None:
        if self.placeholder_active:
            return

        text = self.get()

        if not text:
            return

        if text[-1] == " ":
            return

        self.insert_text(" ")

    def get(self, *args: Any, **kwargs: Any) -> str:
        if not args:
            if self.placeholder_active:
                return ""

            return super().get("1.0", tk.END).strip()

        return super().get(*args, **kwargs)

    def get_text(self) -> str:
        if self.placeholder_active:
            return ""

        return super().get_text()

    def set_text(self, text: str, *args: Any, **kwargs: Any) -> None:
        check_placeholder = kwargs.get("check_placeholder", True)
        on_change = kwargs.get("on_change", True)
        self.delete("1.0", tk.END)
        self.insert("1.0", text)

        if check_placeholder:
            self.check_placeholder()

        if on_change and not self.placeholder_active:
            self.changes.on_change()

        app.update_input()

    def clear(self, focus: bool = True) -> None:
        self.placeholder_active = False
        self.set_text("")

        if focus:
            self.focus_set()

    def paste(self) -> str:
        if self.placeholder_active:
            self.disable_placeholder()

        result = super().paste()
        self.check_placeholder()

        if not self.placeholder_active:
            self.spellcheck()

        app.update_input()
        return result

    def insert_text(
        self,
        text: str,
        check_placeholder: bool = True,
        index: int = -1,
        add_space: bool = False,
    ) -> None:
        if self.placeholder_active:
            self.disable_placeholder()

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

        if not self.placeholder_active:
            self.changes.on_change()

        if check_placeholder:
            self.check_placeholder()

    def delete_text(self, start: int, chars: int) -> None:
        if self.placeholder_active:
            self.disable_placeholder()

        insert_line = self.index(tk.INSERT).split(".")[0]
        start_index = f"{insert_line}.{start}"
        end_index = f"{start_index}+{chars}c"
        self.delete(start_index, end_index)

        if not self.placeholder_active:
            self.changes.on_change()

    def bind_mousewheel(self) -> None:
        def scroll(direction: str) -> None:
            units = 2

            if direction == "up":
                self.yview_scroll(-units, "units")
            elif direction == "down":
                self.yview_scroll(units, "units")

            ToolTip.hide_all()

        self.bind("<Button-4>", lambda e: scroll("up"))
        self.bind("<Button-5>", lambda e: scroll("down"))

    def spellcheck(self) -> None:
        if self.placeholder_active:
            return

        spellcheck.check(self, "input")

    def on_focus_in(self) -> None:
        self.on_focus_change("in")

        if not self.placeholder_active:
            self.spellcheck()

    def on_focus_change(self, mode: str) -> None:
        if mode == "out":
            self.deselect_all()
            self.focused = False
        elif mode == "in":
            self.focused = True

        self.check_placeholder()

    def enable_placeholder(self) -> None:
        if self.placeholder_active:
            return

        self.placeholder_active = True
        self.set_text(self.get_placeholder(), check_placeholder=False)
        self.configure(foreground=app.theme.entry_placeholder_color)
        self.tag_remove("misspelled", "1.0", tk.END)

    def disable_placeholder(self) -> None:
        if not self.placeholder_active:
            return

        self.placeholder_active = False
        raw_text = super().get("1.0", "end-1c")
        full_placeholder = self.get_placeholder()

        if raw_text.strip() == full_placeholder:
            self.set_text("", check_placeholder=False)
        elif full_placeholder in raw_text:
            new_text = raw_text.replace(full_placeholder, "", 1)
            self.set_text(new_text, check_placeholder=False)

        self.configure(foreground=app.theme.entry_foreground)

    def check_placeholder(self) -> None:
        if not self.get_placeholder():
            return

        raw_text = super().get("1.0", "end-1c").strip()

        if self.focused:
            self.disable_placeholder()
        elif self.placeholder_active:
            if raw_text != self.get_placeholder():
                self.disable_placeholder()
        elif not raw_text:
            self.enable_placeholder()

    def on_drop(self, event: Any) -> str:
        self.set_text(event.data)
        return "break"

    def get_placeholder(self) -> str:
        if args.input_placeholder and self.placeholder_extra:
            extra = " - ".join(self.placeholder_extra)
            items = [self.placeholder, extra]
            return "\n".join(items)

        if args.input_placeholder:
            return args.input_placeholder

        if self.placeholder_extra:
            return "\n".join(self.placeholder_extra)

        return ""

    def update_placeholder(self) -> None:
        self.disable_placeholder()
        self.placeholder_extra.clear()

        if args.model_in_input:
            if config.models:
                self.placeholder_extra.append(config.models[0])

        self.check_placeholder()

    def update_theme(self) -> None:
        self.configure(font=app.theme.font("input"))
        self.configure(background=app.theme.entry_background)
        self.configure(foreground=app.theme.entry_foreground)
        self.configure(insertbackground=app.theme.entry_insert)

        self.configure(
            selectbackground=app.theme.entry_selection_background,
            selectforeground=app.theme.entry_selection_foreground,
            inactiveselectbackground=app.theme.entry_selection_background,
        )

        self.configure(highlightbackground=app.theme.entry_background)
        self.configure(highlightcolor=app.theme.entry_background)

        if self.placeholder_active:
            self.configure(foreground=app.theme.entry_placeholder_color)

    def on_enter(self, event: Any) -> str | None:
        if args.submit_on_enter:
            inputcontrol.focus()
            inputcontrol.submit()
            return "break"

        if args.write_prompt_on_newline:
            inputcontrol.focus()
            inputcontrol.write(add_line=True)
            return "break"

        inputcontrol.focus()
        return None

    def on_shift_enter(self, event: Any) -> str | None:
        if args.write_prompt_on_newline:
            inputcontrol.focus()
            inputcontrol.write(add_line=True)
            return "break"

        inputcontrol.focus()
        return None

    def on_ctrl_enter(self, event: Any) -> str:
        inputcontrol.focus()
        inputcontrol.submit()
        return "break"

    def on_ctrl_shift_enter(self, event: Any) -> str:
        inputcontrol.focus()
        inputcontrol.submit(no_history=True)
        return "break"

    def just_break(self, event: Any) -> str:
        return "break"


class InputControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.input: InputBox
        self.autocomplete: list[str] = []
        self.last_delete_press = 0.0
        self.triggers: dict[str, str] = {}
        self.picked_models: list[str] = []
        self.min_font_size = 10
        self.max_font_size = 28

    def fill(self) -> None:
        from .widgets import widgets

        frame_data = widgets.frame_data_input
        frame_data.frame.rowconfigure(0, weight=0)
        self.input = InputBox(frame_data.frame)

        if isinstance(self.input, tk.Text):
            self.input.configure(height=1)

        self.input.grid(row=0, column=0, sticky="nsew", padx=3, pady=0)
        frame_data.do_expand(0)
        widgets.input = self.input
        widgets.input_frame = frame_data.frame
        ToolTip(self.input, app.lang("tip_input"))

        btn_box = tk.Frame(
            frame_data.frame,
            bg=app.theme.entry_background,
            bd=0,
            highlightthickness=0,
        )

        btn_box.grid(row=0, column=1, sticky="ns", padx=(0, 3), pady=0)

        # ---- Top Row ----

        top_frm = tk.Frame(
            btn_box, bg=app.theme.entry_background, bd=0, highlightthickness=0
        )

        top_frm.pack(fill="x", pady=(3, 2))
        top_frm.grid_columnconfigure(0, weight=1, uniform="btn")
        top_frm.grid_columnconfigure(1, weight=1, uniform="btn")
        top_fd = FrameData(top_frm)

        self.write_button = widgetutils.make_button(
            top_fd, app.lang("btn_write"), lambda e: self.write()
        )

        self.write_button.grid(sticky="ew")

        ToolTip(self.write_button, app.lang("tip_write_button"))

        self.files_button = widgetutils.make_button(
            top_fd, app.lang("btn_files"), lambda: filecontrol.edit_files()
        )

        self.files_button.grid(sticky="ew")
        ToolTip(self.files_button, app.lang("tip_files_button"))

        # Bottom row

        bot_frm = tk.Frame(
            btn_box, bg=app.theme.entry_background, bd=0, highlightthickness=0
        )

        bot_frm.pack(fill="x", pady=(1, 0))
        bot_frm.grid_columnconfigure(0, weight=1, uniform="btn")
        bot_frm.grid_columnconfigure(1, weight=1, uniform="btn")
        bot_fd = FrameData(bot_frm)

        recent_button = widgetutils.make_button(
            bot_fd, app.lang("btn_recent"), lambda e: self.show_context(e, "items")
        )

        recent_button.grid(sticky="ew")
        ToolTip(recent_button, app.lang("tip_recent_button"))

        send_container = tk.Frame(
            bot_frm, bg=app.theme.entry_background, bd=0, highlightthickness=0
        )

        send_container.grid(row=0, column=1, sticky="nsew")
        send_container.grid_columnconfigure(0, weight=1)
        send_container.grid_columnconfigure(1, weight=0)

        submit_button = widgetutils.get_button(
            send_container,
            app.lang("btn_send"),
            lambda: self.submit(),
        )

        submit_button.grid(
            row=0, column=0, padx=(app.theme.padx, 1), pady=app.theme.pady, sticky="ew"
        )

        submit_button.set_bind("<Button-2>", lambda e: self.show_send_menu(e))
        submit_button.set_bind("<Button-3>", lambda e: self.show_send_menu(e))
        ToolTip(submit_button, app.lang("tip_submit_button"))

        arrow_button = widgetutils.get_button(
            send_container,
            "▼",
            lambda e=None: self.show_send_menu(e),
            width=2,
        )

        arrow_button.grid(
            row=0,
            column=1,
            padx=(1, app.theme.padx),
            pady=app.theme.pady,
            sticky="nsew",
        )

        ToolTip(arrow_button, app.lang("tip_submit_button"))
        self.input.bind_mousewheel()

        for trigger in args.triggers:
            self.set_trigger(trigger)

    def bind(self) -> None:
        self.write_button.set_bind("<Button-2>", lambda e: self.clear())
        self.files_button.set_bind("<Button-2>", lambda e: filecontrol.clear())
        self.input.bind("<Button-3>", lambda e: self.on_input_right_click(e))
        self.input.bind("<Button-4>", lambda e: self.on_wheel_up(e))
        self.input.bind("<Button-5>", lambda e: self.on_wheel_down(e))

    def on_wheel_up(self, event: Any) -> None:
        from .keyboard import keyboard

        if keyboard.shift:
            self.history_up()

    def on_wheel_down(self, event: Any) -> None:
        from .keyboard import keyboard

        if keyboard.shift:
            self.history_down()

    def on_input_right_click(self, event: Any) -> None:
        click_index = self.input.index(f"@{event.x},{event.y}")
        tags = self.input.tag_names(click_index)

        if "misspelled" in tags:
            spellcheck.show_menu(self.input, event, click_index)
        else:
            if args.full_input_context:
                mode = "full"
            else:
                mode = "normal"

            self.show_context(event, mode)

    def show_context(self, event: Any = None, mode: str = "normal") -> None:
        from .widgets import widgets

        def action(text: str) -> None:
            self.write(text=text)

        def forget(text: str) -> None:
            filesctrl.remove_input(text)
            self.show_context(event, mode)

        widgets.show_menu_items(
            "input",
            "inputs",
            lambda s: action(s),
            event,
            alt_cmd=lambda s: forget(s),
            mode=mode,
        )

    def focus(self) -> None:
        if Dialog.has_modal():
            return

        self.input.focus_set()
        self.input.on_focus_change("in")

    def apply_history(self, inputs: list[str]) -> None:
        text = inputs[self.history_index]
        self.set(text)

    def get_history_list(
        self, force_no_cmds: bool = False, no_multi: bool = False
    ) -> list[str]:
        inputs = filesctrl.get_list("inputs")

        if no_multi:
            inputs = [i for i in inputs if ("\n" not in i)]

        if force_no_cmds or (not args.command_history):
            inputs = [i for i in inputs if (not commands.is_command(i))]

        return inputs

    def get(self) -> str:
        return self.input.get()

    def history_up(self) -> None:
        inputs = self.get_history_list(no_multi=False)

        if not inputs:
            return

        if self.history_index < len(inputs) - 1:
            self.history_index += 1
            self.apply_history(inputs)

    def history_down(self) -> None:
        inputs = self.get_history_list(no_multi=False)

        if not inputs:
            return

        if self.history_index > 0:
            self.history_index -= 1
            self.apply_history(inputs)
        elif self.history_index == 0:
            self.clear()

    def set(self, text: str) -> None:
        self.input.set_text(text)
        self.input.update_idletasks()
        self.input.focus_end()
        self.focus()

    def clear(self) -> None:
        self.input.clear()
        self.reset_history_index()

    def full_clear(self, force: bool = False) -> None:
        if (not self.input.get()) and (not filecontrol.get()):
            return

        def action() -> None:
            self.clear()
            filecontrol.clear()

        if force:
            action()
            return

        Dialog.show_confirm(app.lang("clear_input_and_files"), lambda: action())

    def reset_history_index(self) -> None:
        self.history_index = -1

    def insert_name(self, who: str) -> None:
        name = getattr(config, f"name_{who}")
        text = self.input.get()

        if (not text) or text.endswith(" "):
            self.input.insert_text(name)
        else:
            self.input.insert_text(f" {name}")

        self.input.focus_end()

    def submit(
        self,
        tab_id: str | None = None,
        text: str | None = None,
        files: list[str] | None = None,
        no_history: bool = False,
        mode: str = "normal",
        model: str | list[str] = "",
    ) -> None:
        from .models import models
        from .display import display

        if not model:
            if self.picked_models:
                model = self.picked_models

                if args.clear_model_picker:
                    self.picked_models = []

        if not text:
            text = self.input.get()

        text = text.strip()

        if not tab_id:
            tab_id = display.current_tab

        tab = display.get_tab(tab_id)

        if not tab:
            return

        if not files:
            files = filecontrol.get(True)

        text = self.replace_trigger(text)
        text = variables.replace_variables(text)
        recent_text = text

        if args.expand_fragments_recent:
            recent_text = fragments.replace(recent_text)

        if args.expand_fragments_prompt:
            text = fragments.replace(text)

        text = utils.replace_keywords(text)
        recent_text = utils.replace_keywords(recent_text)

        if (not text) and (not files):
            return

        if (not text) and (not args.submit_just_files):
            return

        if not text:
            fw = utils.singular_or_plural(len(files), "File", "Files")
            text = f"{fw} attached."

        def add_input() -> None:
            if recent_text and (mode == "normal"):
                filesctrl.add_input(recent_text)

        def add_words() -> None:
            if recent_text:
                self.add_words(recent_text)

        if text or files:
            self.clear()

            if text:
                if args.commands:
                    if commands.exec(text):
                        if args.command_history:
                            add_input()

                        add_words()
                        return

                add_input()
                add_words()

            if tab.mode == "ignore":
                return

            display.to_bottom()

            prompt = {
                "text": text,
                "files": files,
                "no_history": no_history,
                "model": model,
            }

            def stream() -> None:
                models.stream(prompt, tab.tab_id)
                filecontrol.hide_filebox()

            def action(check_length: bool = True) -> None:
                if check_length and (len(text) > args.max_prompt_length):
                    chars = app.lang("characters").lower()

                    Dialog.show_confirm(
                        f"{app.lang('submit_long_prompt')}\n{len(text)} {chars}",
                        lambda: action(False),
                    )

                    return

                stream()

            if files and args.confirm_files_prompt:
                num = len(files)

                Dialog.show_confirm(
                    f"{app.lang('upload_files')} ({num}) ?", lambda: action()
                )
            else:
                action()

    def update_font(self) -> None:
        from .app import app

        if hasattr(self, "input"):
            self.input.configure(font=app.theme.font("input"))

    def update_font_write(self) -> None:
        from .app import app

        Dialog.update_font("write", font=app.theme.font("write"))

    def update_theme(self) -> None:
        if hasattr(self, "input"):
            self.input.update_theme()

            for child in self.input.master.winfo_children():
                if child.winfo_class() == "Frame":
                    try:
                        child.configure({"background": app.theme.entry_background})
                    except Exception:
                        pass

                    for sub in child.winfo_children():
                        if sub.winfo_class() == "Frame":
                            try:
                                sub.configure(
                                    {"background": app.theme.entry_background}
                                )
                            except Exception:
                                pass

                            for sub2 in sub.winfo_children():
                                if sub2.winfo_class() == "Frame" and not hasattr(
                                    sub2, "update_theme"
                                ):
                                    try:
                                        sub2.configure(
                                            {"background": app.theme.entry_background}
                                        )
                                    except Exception:
                                        pass

    def setup(self) -> None:
        path = paths.autocomplete

        if path.exists() and path.is_file():
            try:
                self.autocomplete = filesctrl.load(path)
            except BaseException as e:
                utils.error(e)
                self.autocomplete = []
        else:
            self.autocomplete = []

        self.check()

    def check(self) -> None:
        from .display import display

        text = args.input.strip()
        files = [f.strip() for f in args.files if f.strip()]

        if (not text) and (not files):
            return

        tab_id = display.current_tab

        if args.clean_slate:
            is_command = text and commands.is_command(text)

            if not is_command:
                if not display.tab_is_empty(tab_id):
                    tab_id = display.make_tab()

        if not tab_id:
            return

        self.submit(tab_id=tab_id, text=text, files=files)

    def add_words(self, text: str) -> None:
        from .console import console

        if not args.input_memory:
            return

        words = text.split()
        added = False

        for word in words:
            clean_word = utils.clean_text(word)
            len_words = len(clean_word)

            if len_words < args.input_memory_min:
                continue

            if len_words > args.input_memory_max:
                continue

            if commands.is_command(clean_word):
                continue

            if clean_word not in self.autocomplete:
                self.autocomplete.append(clean_word)
                console.add_word(clean_word)
                added = True

            n = args.input_memory_max_items
            self.autocomplete = self.autocomplete[-n:]

        if added:
            filesctrl.save(paths.autocomplete, self.autocomplete)

    def write(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:
        from .textbox import TextBox

        self.write_action_ran = False
        self.write_cancel_ran = False

        def on_right_click(event: Any, textbox: TextBox) -> None:
            menu = Menu()
            text = textbox.get_text()
            menu.add(text=app.lang("ctx_copy"), command=lambda e: textbox.copy())
            menu.add(text=app.lang("ctx_paste"), command=lambda e: textbox.paste())
            text = textbox.get_text()

            if text:
                menu.add(text=app.lang("ctx_clear"), command=lambda e: textbox.clear())

            menu.show(event)

        def action(ans: dict[str, Any]) -> None:
            self.write_action_ran = True
            oktext = ans["text"].strip()
            oktext = utils.remove_multiple_lines(oktext)
            self.set(oktext)

            if args.submit_on_write:
                self.submit()

        def cmd_cancel(ans: dict[str, Any]) -> None:
            self.write_cancel_ran = True

        def on_hide() -> None:
            current_text = ""
            if args.write_prompt_sync:
                current_text = Dialog.get_textbox()

            def after_hide() -> None:
                if self.write_cancel_ran or self.write_action_ran:
                    return

                if args.write_prompt_sync:
                    oktext = current_text.strip()
                    oktext = utils.remove_multiple_lines(oktext)
                    self.set(oktext)

            self.input.after(10, after_hide)

        if not text:
            text = self.input.get().strip()

        if text and add_line:
            text += "\n"

        cmds = Commands()
        cmds.add(
            app.lang("verb_fix"),
            self.fix,
            no_hide=True,
            tooltip=app.lang("tip_fix"),
        )

        def wheel_up() -> None:
            if not args.display_wheel:
                return

            inputcontrol.increase_font_write()

        def wheel_down() -> None:
            if not args.display_wheel:
                return

            inputcontrol.decrease_font_write()

        def increase_font() -> None:
            inputcontrol.increase_font_write()

        def decrease_font() -> None:
            inputcontrol.decrease_font_write()

        def reset_font() -> None:
            inputcontrol.reset_font_write()

        Dialog.show_textbox(
            "write",
            app.lang("title_write"),
            action,
            cmd_cancel=cmd_cancel,
            on_right_click=on_right_click,
            value=text,
            start_maximized=maxed,
            on_hide=on_hide,
            commands=cmds,
            font=app.theme.font("write"),
            on_wheel_up=wheel_up,
            on_wheel_down=wheel_down,
            on_ctrl_plus=increase_font,
            on_ctrl_minus=decrease_font,
            on_ctrl_zero=reset_font,
        )

    def input_command(self, text: str | None = None, maxed: bool = False) -> None:
        if text:
            self.submit(text=text)
        else:
            self.write(maxed=maxed)

    def paste(self) -> None:
        self.input.paste()

    def on_delete(self) -> bool:
        from .close import close

        if Dialog.open():
            return False

        now = utils.now()
        last_press = self.last_delete_press
        self.last_delete_press = now

        if (now - last_press) < 0.2:
            return False

        text = self.input.get()

        if not text:
            close.close()
            return True

        return False

    def set_trigger(self, cmd: str) -> None:
        from .display import display

        def fmt() -> None:
            display.print("Format: [trigger] = [value]")

        if " " not in cmd:
            fmt()
            return

        trigger, value = utils.cmd_value(cmd, separator="=")

        if (not trigger) or (not value):
            fmt()
            return

        self.do_set_trigger(trigger, value)

    def do_set_trigger(self, name: str, value: str, feedback: bool = True) -> None:
        from .display import display

        self.triggers[name] = value

        if feedback:
            v = variables.varname(name)
            display.print(f"Set Trigger: `{v}` is now `{value}`", do_format=True)

    def replace_trigger(self, text: str) -> str:
        for trigger in self.triggers:
            if text == trigger:
                return self.triggers[trigger]

        return text

    def prompt_command(self, text: str, force: bool = False) -> None:
        from .display import display

        if not text:
            return

        if force:
            ans = display.new_tab(force_close=force)
        else:
            ans = display.new_tab(close_tabs=False)

        if ans:
            self.submit(text=text)

    def clean_insert(self, text: str, right_space: bool = True) -> None:
        current = self.input.get()

        if not current:
            new_text = text

            if right_space:
                new_text += " "

            self.set(new_text)
            return

        new_text = f"{current} {text}"
        new_text = utils.remove_multiple_spaces_last(new_text)

        if right_space:
            new_text += " "

        self.set(new_text)

    def to_bottom(self) -> None:
        self.input.to_bottom()

    def pick_models(self) -> None:
        def on_pick(models: list[str]) -> None:
            self.picked_models = models

        PickModelsDialog.show(on_pick, self.picked_models)

    def show_send_menu(self, event: Any) -> None:
        from .display import display

        menu = Menu()
        text = self.get()

        if text:
            menu.add(
                text=app.lang("menu_no_history"),
                command=lambda e: self.submit(no_history=True),
            )

        if len(config.models) > 1:
            menu.add(
                text=app.lang("menu_pick_models"), command=lambda e: self.pick_models()
            )

            if text:
                menu.add(
                    text=app.lang("menu_all_models"),
                    command=lambda e: self.all_models(),
                )

        fragments = config.get("fragments")

        if fragments and fragments.strip():
            menu.add(
                text=app.lang("title_fragments"),
                command=lambda e: self.show_fragments_menu(e),
            )

        if not display.tab_is_empty():
            menu.add(text="Fork", command=lambda e: display.fork_tab())

        menu.show(event)

    def show_fragments_menu(self, event: Any) -> None:
        menu = Menu()
        fragment_dict = fragments.parse_fragments()

        for key in fragment_dict:
            menu.add(text=key, command=lambda e, k=key: self.insert_fragment(k))

        menu.show(event)

    def insert_fragment(self, key: str) -> None:
        if self.input.placeholder_active:
            left_text = ""
            right_text = ""
        else:
            left_text = self.input.get("1.0", tk.INSERT)
            right_text = self.input.get(tk.INSERT, "end-1c")

        text = f"{args.fragment_start}{key}{args.fragment_end}"
        text = utils.smart_spacing(left_text, text, right_text)
        self.input.insert_text(text)
        self.focus()

    def all_models(self) -> None:
        def action() -> None:
            self.submit(model="all")

        num = len(config.models)

        word = utils.singular_or_plural(
            num, app.lang("model_single"), app.lang("model_plural")
        )

        info = f"{num} {word}"
        Dialog.show_confirm(f"{app.lang('use_all_models')}\n{info}", lambda: action())

    def update_placeholder(self) -> None:
        if hasattr(self, "input"):
            self.input.update_placeholder()

    def fix(self, event: Any) -> None:
        from .models import models

        target_model = args.fixer_model

        if not target_model:
            if config.models:
                target_model = config.models[0]
            else:
                return

        text = event.get("textbox", "")

        if not text.strip():
            return

        Dialog.set_title(app.lang("fixing"))

        def do_fix() -> None:
            fixed_text = ""

            try:
                fixed_text = models.fix_text(text, target_model)
            finally:
                app.root.after(0, lambda: Dialog.set_title(app.lang("title_write")))

            if fixed_text:
                app.root.after(0, lambda: Dialog.set_textbox(fixed_text))

        threading.Thread(target=do_fix, daemon=True).start()

    def apply_font_size(self, size: int) -> None:
        config.set("font_size_input", size)
        self.update_font()

    def decrease_font(self) -> None:
        new_size = config.font_size_input - 1

        if new_size < self.min_font_size:
            return

        self.apply_font_size(new_size)

    def increase_font(self) -> None:
        new_size = config.font_size_input + 1

        if new_size > self.max_font_size:
            return

        self.apply_font_size(new_size)

    def reset_font(self) -> None:
        config.reset_one("font_size_input", False)
        self.update_font()

    def apply_font_size_write(self, size: int) -> None:
        config.set("font_size_write", size)
        self.update_font()

    def decrease_font_write(self) -> None:
        new_size = config.font_size_write - 1

        if new_size < self.min_font_size:
            return

        self.apply_font_size_write(new_size)

    def increase_font_write(self) -> None:
        new_size = config.font_size_write + 1

        if new_size > self.max_font_size:
            return

        self.apply_font_size_write(new_size)

    def reset_font_write(self) -> None:
        config.reset_one("font_size_write", False)
        self.update_font()


class PickModelsDialog:
    @staticmethod
    def show(submit_callback: Any, picked_models: list[str] | None = None) -> None:
        from .modelcontrol import modelcontrol

        if picked_models is None:
            picked_models = []

        models = config.models

        if not models:
            Dialog.show_message("No recent models found.")
            return

        dialog = Dialog(app.lang("menu_pick_models"), top_frame=True)

        canvas = tk.Canvas(
            dialog.top_frame,
            borderwidth=0,
            highlightthickness=0,
            background=app.theme.dialog_background,
            width=450,
            height=300,
        )

        scrollbar = ttk.Scrollbar(
            dialog.top_frame, orient="vertical", command=canvas.yview
        )

        inner_frame = tk.Frame(canvas, background=app.theme.dialog_background)

        inner_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        def set_scrollbar(first: str, last: str) -> None:
            scrollbar.set(first, last)

            if float(first) <= 0.0 and float(last) >= 1.0:
                if scrollbar.winfo_ismapped():
                    scrollbar.pack_forget()
            elif not scrollbar.winfo_ismapped():
                scrollbar.pack(side="right", fill="y")

        def on_mousewheel(event: Any) -> None:
            if not scrollbar.winfo_ismapped():
                return

            if getattr(event, "num", 0) == 4 or getattr(event, "delta", 0) > 0:
                canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", 0) == 5 or getattr(event, "delta", 0) < 0:
                canvas.yview_scroll(1, "units")

        canvas.bind("<Button-4>", on_mousewheel)
        canvas.bind("<Button-5>", on_mousewheel)
        canvas.bind("<MouseWheel>", on_mousewheel)
        inner_frame.bind("<Button-4>", on_mousewheel)
        inner_frame.bind("<Button-5>", on_mousewheel)
        inner_frame.bind("<MouseWheel>", on_mousewheel)
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")
        canvas.configure(yscrollcommand=set_scrollbar)  # type: ignore
        canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")
        vars_dict = {}

        for model in models:
            display_text = modelcontrol.replace_llama_text(model)
            var = tk.BooleanVar(value=(model in picked_models))
            vars_dict[model] = var
            item_frame = tk.Frame(inner_frame, background=app.theme.dialog_background)
            item_frame.pack(anchor="w", pady=2)

            cb = tk.Checkbutton(
                item_frame,
                variable=var,
                bg=app.theme.dialog_background,
                fg=app.theme.dialog_foreground,
                selectcolor=app.theme.dialog_background,
                activebackground=app.theme.dialog_background,
                activeforeground=app.theme.dialog_foreground,
                cursor="hand2",
                borderwidth=0,
                highlightthickness=0,
            )

            cb.pack(side="left")

            label = tk.Label(
                item_frame,
                text=display_text,
                bg=app.theme.dialog_background,
                fg=app.theme.dialog_foreground,
                font=app.theme.font(),
                cursor="hand2",
            )

            label.pack(side="left")
            label.bind("<Button-1>", lambda e, v=var: v.set(not v.get()))  # type: ignore
            ToolTip(label, model)
            cb.bind("<Button-4>", on_mousewheel)
            cb.bind("<Button-5>", on_mousewheel)
            cb.bind("<MouseWheel>", on_mousewheel)
            label.bind("<Button-4>", on_mousewheel)
            label.bind("<Button-5>", on_mousewheel)
            label.bind("<MouseWheel>", on_mousewheel)
            item_frame.bind("<Button-4>", on_mousewheel)
            item_frame.bind("<Button-5>", on_mousewheel)
            item_frame.bind("<MouseWheel>", on_mousewheel)

        original_models = list(picked_models)

        def on_toggle(*args: Any) -> None:
            selected = [m for m, v in vars_dict.items() if v.get()]
            submit_callback(selected)

        for var in vars_dict.values():
            var.trace_add("write", on_toggle)

        def on_ok(ans: Any = None) -> None:
            selected = [m for m, v in vars_dict.items() if v.get()]
            submit_callback(selected)

        def on_cancel(ans: Any = None) -> None:
            submit_callback(original_models)

        state = {"is_maximized": False}

        def do_max(ans: Any = None) -> None:
            if state["is_maximized"]:
                state["is_maximized"] = False
                dialog.root.grid_columnconfigure(0, weight=0)
                dialog.root.grid_rowconfigure(0, weight=0)
                dialog.main.grid_columnconfigure(0, weight=0)
                dialog.main.grid_rowconfigure(0, weight=0)
                dialog.container.grid_columnconfigure(0, weight=0)
                dialog.container.grid_rowconfigure(1, weight=0)
                dialog.top_frame.grid_columnconfigure(0, weight=0)
                dialog.top_frame.grid_rowconfigure(0, weight=0)
                dialog.root.place_forget()
                dialog.show()
            else:
                state["is_maximized"] = True

                dialog.root.place(
                    x=0,
                    y=0,
                    width=app.main_frame.winfo_width(),
                    height=app.main_frame.winfo_height(),
                )

                dialog.root.grid_columnconfigure(0, weight=1)
                dialog.root.grid_rowconfigure(0, weight=1)
                dialog.main.grid_columnconfigure(0, weight=1)
                dialog.main.grid_rowconfigure(0, weight=1)
                dialog.container.grid_columnconfigure(0, weight=1)
                dialog.container.grid_rowconfigure(1, weight=1)
                dialog.top_frame.grid_columnconfigure(0, weight=1)
                dialog.top_frame.grid_rowconfigure(0, weight=1)

        def select_all(ans: Any = None) -> None:
            for v in vars_dict.values():
                v.set(True)

        def select_none(ans: Any = None) -> None:
            for v in vars_dict.values():
                v.set(False)

        cmds = Commands()
        cmds.add(app.lang("cmd_cancel"), on_cancel)
        cmds.add(app.lang("cmd_max"), do_max, no_hide=True)
        cmds.add(app.lang("btn_all"), select_all, no_hide=True)
        cmds.add(app.lang("btn_none"), select_none, no_hide=True)
        cmds.add(app.lang("cmd_ok"), on_ok)
        dialog.build_commands(dialog, cmds)
        dialog.show()


inputcontrol = InputControl()
