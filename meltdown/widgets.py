from __future__ import annotations

# Standard
import tkinter as tk
from tkinter import ttk
from typing import Any
from collections.abc import Callable
from pathlib import Path

# Modules
from .args import args
from .app import app
from .config import config
from .tooltips import ToolTip
from .menus import Menu
from .dialogs import Dialog
from .entrybox import EntryBox
from .filecontrol import filecontrol
from .inputcontrol import inputcontrol, InputBox
from .modelcontrol import modelcontrol
from .filebox import FileBox
from .modelbox import ModelBox
from .display import display
from .commands import commands
from .framedata import FrameData
from .files import files
from .utils import utils
from .models import models
from .autoscroll import autoscroll
from .close import close
from .scrollers import scrollers
from .widgetutils import widgetutils
from .wheel import wheel
from .combobux import ComboBux
from .logs import logs
from .upload import upload
from .scripts import scripts


ListBox = (FileBox, ModelBox)
Gettable = (EntryBox, ttk.Combobox, InputBox)
TextWidget = (EntryBox, tk.Text)


class Widgets:
    def __init__(self) -> None:
        self.input: InputBox
        self.canvas_scroll = 1
        self.cpu: tk.StringVar
        self.ram: tk.StringVar
        self.temp: tk.StringVar
        self.gpu: tk.StringVar
        self.gpu_ram: tk.StringVar
        self.gpu_temp: tk.StringVar
        self.cpu_text: tk.Label
        self.ram_text: tk.Label
        self.temp_text: tk.Label
        self.gpu_text: tk.Label
        self.gpu_ram_text: tk.Label
        self.gpu_temp_text: tk.Label
        self.user_label: tk.Label
        self.avatar_user: EntryBox
        self.name_user: EntryBox
        self.ai_label: tk.Label
        self.avatar_ai: EntryBox
        self.name_ai: EntryBox
        self.history_label: tk.Label
        self.history: EntryBox
        self.max_tokens_label: tk.Label
        self.max_tokens: EntryBox
        self.search_label: tk.Label
        self.search_tool: ComboBux
        self.image_label: tk.Label
        self.image_tool: ComboBux
        self.memory_label: tk.Label
        self.memory_tool: ComboBux
        self.document_tool: ComboBux
        self.clipboard_label: tk.Label
        self.clipboard_tool: ComboBux
        self.temperature_label: tk.Label
        self.temperature: EntryBox
        self.seed_label: tk.Label
        self.seed: EntryBox
        self.scroller_buttons: tk.Frame
        self.buttons_frame: tk.Frame
        self.top_frame: tk.Frame
        self.scroller_details_1: tk.Frame
        self.scroller_details_2: tk.Frame

    def make(self) -> None:
        from .command_spec import command_spec

        # Buttons
        app.main_frame.grid_columnconfigure(FrameData.frame_number, weight=1)
        scrollers.add(self, "buttons")
        self.top_frame = self.buttons_frame
        frame_data_buttons = FrameData(self.scroller_buttons)

        self.main_menu_button = widgetutils.make_button(
            frame_data_buttons,
            app.lang("btn_main_menu"),
            lambda e: self.show_main_menu(e),
        )

        ToolTip(self.main_menu_button, app.lang("tip_main_menu"))

        self.models_menu_button = widgetutils.make_button(
            frame_data_buttons,
            app.lang("btn_models_menu"),
            lambda e: modelcontrol.edit_models(),
        )

        ToolTip(self.models_menu_button, app.lang("tip_models_menu"))

        self.new_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_new_tab"), lambda: display.new_tab()
        )

        ToolTip(self.new_button, app.lang("tip_new_button"))

        self.stop_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_stop"), lambda: self.stop_stream()
        )

        ToolTip(self.stop_button, app.lang("tip_stop_button"))

        self.clear_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_clear"), lambda: display.clear()
        )

        ToolTip(self.clear_button, app.lang("tip_clear_button"))

        self.back_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_go_back"), lambda: display.go_back()
        )

        ToolTip(self.back_button, app.lang("tip_go_back_button"))

        self.top_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_top"), lambda: display.to_top()
        )

        ToolTip(self.top_button, app.lang("tip_top_button"))

        self.save_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_save"), lambda: logs.to_text()
        )

        ToolTip(self.save_button, app.lang("tip_save_button"))

        self.upload_button = widgetutils.make_button(
            frame_data_buttons,
            app.lang("btn_upload"),
            lambda: upload.upload_picker(mode="markdown"),
        )

        ToolTip(self.upload_button, app.lang("tip_upload_button"))

        self.close_button = widgetutils.make_button(
            frame_data_buttons, app.lang("btn_close"), lambda: close.close()
        )

        ToolTip(self.close_button, app.lang("tip_close_button"))

        self.more_menu_button = widgetutils.make_button(
            frame_data_buttons,
            app.lang("btn_more"),
            lambda e: self.show_more_menu(e),
        )

        ToolTip(self.more_menu_button, app.lang("tip_more_menu"))
        self.top_custom_buttons = []

        for btn_arg in args.top_buttons:
            parts = btn_arg.split(" ", 1)

            if len(parts) == 2:
                label = parts[0]
                rest = parts[1]
                cmd = rest
                color = ""
                rest_parts = rest.rsplit(" ", 1)

                if len(rest_parts) == 2:
                    possible_color = rest_parts[1]

                    if utils.is_color(possible_color):
                        color = utils.clean_color(possible_color)
                        cmd = rest_parts[0]

                if not cmd.startswith(args.command_prefix):
                    cmd = args.command_prefix + cmd

                base_cmd = self.command_name(cmd)
                info = app.lang("btn_run_cmd")

                if base_cmd in command_spec.commands:
                    info = command_spec.commands[base_cmd]["info"]

                tooltip_text = f"{info} ({cmd})"

                btn = widgetutils.make_button(
                    frame_data_buttons,
                    label,
                    lambda e=None, cmd=cmd: commands.exec(cmd),
                )

                if color:
                    btn.set_custom_color(color)

                ToolTip(btn, tooltip_text)
                self.top_custom_buttons.append(btn)

        # Scrollers
        scrollers.add(self, "details_1")
        scrollers.add(self, "details_2")

        # Display
        app.main_frame.grid_rowconfigure(FrameData.frame_number, weight=1)
        frame_data_display = widgetutils.make_frame()
        self.display_frame = frame_data_display.frame
        self.display_frame.grid_rowconfigure(0, weight=1)
        self.display_frame.grid_columnconfigure(0, weight=1)

        # File
        self.frame_data_file = widgetutils.make_frame()

        # Input
        self.frame_data_input = widgetutils.make_frame()
        self.input_frame = self.frame_data_input.frame

        self.models_menu = Menu()
        self.systems_menu = Menu()
        self.files_menu = Menu()
        self.inputs_menu = Menu()
        self.avatar_user_menu = Menu()
        self.avatar_ai_menu = Menu()
        self.name_user_menu = Menu()
        self.name_ai_menu = Menu()

    def update_theme(self) -> None:
        self.buttons_frame.configure(background=app.theme.background_color)
        self.display_frame.configure(background=app.theme.background_color)
        self.frame_data_file.frame.configure(background=app.theme.background_color)
        self.input_frame.configure(background=app.theme.background_color)
        self.main_menu_button.update_theme()
        self.models_menu_button.update_theme()
        self.new_button.update_theme()
        self.stop_button.update_theme()
        self.clear_button.update_theme()
        self.back_button.update_theme()
        self.top_button.update_theme()
        self.save_button.update_theme()
        self.upload_button.update_theme()
        self.close_button.update_theme()
        self.more_menu_button.update_theme()

        for btn in self.top_custom_buttons:
            btn.update_theme()

        for name in ["buttons", "details_1", "details_2"]:
            main_frame = getattr(self, f"{name}_frame", None)

            if main_frame:
                main_frame.configure(background=app.theme.background_color)

                for child in main_frame.winfo_children():
                    if child.winfo_class() in ("Frame", "Canvas"):
                        child.configure(background=app.theme.background_color)

                        for grandchild in child.winfo_children():
                            if grandchild.winfo_class() in ("Frame", "Canvas"):
                                grandchild.configure(
                                    background=app.theme.background_color
                                )

    def command_name(self, cmd: str) -> str:
        base_cmd = cmd.split(" ", 1)[0]

        if base_cmd.startswith(args.command_prefix):
            return base_cmd[len(args.command_prefix) :]

        return base_cmd

    def get_widget(self, key: str) -> tk.Widget | None:
        if key == "files":
            return filecontrol.get_filebox()

        if key == "models":
            return modelcontrol.get_modelbox()

        if hasattr(self, key):
            widget = getattr(self, key)

            if not isinstance(widget, tk.Widget):
                return None

            return widget

        return None

    def fill(self) -> None:
        for key in config.defaults():
            self.fill_widget(key, getattr(config, key))

    def fill_widget(self, key: str, value: Any, focus: bool = False) -> None:
        widget = self.get_widget(key)

        if not widget:
            return

        if isinstance(widget, (EntryBox, InputBox)):
            if value not in [None, ""]:
                widget.set_text(str(value))
            else:
                widget.clear(focus=False)

            self.check_move_to_end(key)

            if focus:
                widget.focus_set()
        elif isinstance(widget, ttk.Combobox):
            widgetutils.set_select(widget, value)

    def setup(self) -> None:
        from .display import display
        from .details import details

        inputcontrol.fill()
        details.add_items()

        self.fill()
        self.setup_binds()
        self.setup_widgets()
        self.add_generic_menus()
        self.setup_tooltips()
        self.disable_stop_button()
        scrollers.setup()

        if display.num_tabs() == 0:
            display.make_tab()
        else:
            display.select_last_tab()

        files.load_list("files")

        self.input.focused = False
        self.input.check_placeholder()

    def append_tooltip(self, widget: tk.Widget, text: str) -> None:
        tooltip = ToolTip.get_tooltip(widget)

        if not tooltip:
            return

        tooltip.append_text(f"({text})")

    def setup_tooltips(self) -> None:
        for key in config.defaults():
            widget = self.get_widget(key)

            if widget:
                self.append_tooltip(widget, key)

            label = self.get_widget(f"{key}_label")

            if label:
                self.append_tooltip(label, key)

    def setup_widgets(self) -> None:
        def setup_text_widget(key: str, placeholder: str) -> None:
            widget = self.get_widget(key)

            if not widget:
                return

            if not isinstance(widget, (EntryBox, InputBox)):
                return

            widget.key = key
            widget.placeholder = placeholder
            widget.check_placeholder()
            self.check_move_to_end(key)

            if isinstance(widget, InputBox):
                widget.update_placeholder()

        def setup_combobox(key: str) -> None:
            widget = self.get_widget(key)

            if not widget:
                return

            widget.bind("<<ComboboxSelected>>", lambda e: config.update(key))

        setup_text_widget("input", args.input_placeholder)
        setup_text_widget("avatar_user", "")
        setup_text_widget("name_user", "Name")
        setup_text_widget("avatar_ai", "")
        setup_text_widget("name_ai", "Name")
        setup_text_widget("history", "Int")
        setup_text_widget("max_tokens", "Int")
        setup_text_widget("temperature", "Float")
        setup_text_widget("seed", "Int")
        setup_text_widget("model", "Local path or model name")

        setup_combobox("search_tool")
        setup_combobox("image_tool")
        setup_combobox("memory_tool")
        setup_combobox("document_tool")
        setup_combobox("clipboard_tool")

    def setup_binds(self) -> None:
        self.main_menu_button.set_bind("<Button-2>", lambda e: app.show_about())
        self.main_menu_button.set_bind("<Button-3>", lambda e: commands.show_palette())
        self.more_menu_button.set_bind("<Button-2>", lambda e: self.show_upload())
        self.top_button.set_bind("<Button-2>", lambda e: autoscroll.toggle("up"))
        self.top_button.set_bind("<ButtonRelease-3>", lambda e: self.scroll_up())
        self.close_button.set_bind("<Button-2>", lambda e: close.close_all())

        wheel.bind(
            self.top_button.set_bind,
            lambda e: self.scroll_up(),
            lambda e: self.scroll_down(),
        )

        self.new_button.set_bind(
            "<Button-2>", lambda e: display.new_tab(position="start")
        )

        inputcontrol.bind()

    def add_common_commands(self, menu: Menu, key: str) -> None:
        widget = self.get_widget(key)

        if not widget:
            return

        defvalue = config.get_default(key)
        is_box = isinstance(widget, ListBox)

        if isinstance(widget, Gettable):
            value = widget.get()

            if value:
                selected = ""

                if isinstance(widget, EntryBox):
                    maybesel = widget.get_selected()

                    if maybesel:
                        selected = maybesel

                menu.add(
                    text=app.lang("ctx_copy"),
                    command=lambda e: self.copy(key, text=selected),
                )

            if isinstance(widget, TextWidget):
                menu.add(text=app.lang("ctx_paste"), command=lambda e: self.paste(key))

            if value and (key in config.clearables):
                menu.add(text=app.lang("ctx_clear"), command=lambda e: self.clear(key))
        elif is_box:
            menu.add(text=app.lang("ctx_paste"), command=lambda e: self.paste(key))
            menu.add(text=app.lang("ctx_clear"), command=lambda e: self.clear(key))
            return

        conf_value = config.get(key)

        if defvalue is not None:
            # Decide Reset visibility considering both config value and current widget value
            show_reset = False

            # Consider stored config value
            if conf_value != defvalue:
                show_reset = True

            # Consider live widget value (if different but not yet saved to config)
            if isinstance(widget, Gettable):
                try:
                    wraw: Any = widget.get()
                except BaseException:
                    wraw = None

                if wraw is not None:
                    try:
                        if isinstance(defvalue, bool):
                            wtext = str(wraw)

                            if utils.is_bool_true(wtext):
                                if True != defvalue:
                                    show_reset = True
                            elif utils.is_bool_false(wtext):
                                if False != defvalue:
                                    show_reset = True
                            else:
                                # Unparsable vs bool default -> treat as different
                                show_reset = True
                        elif isinstance(defvalue, int):
                            wvi = int(wraw)

                            if wvi != defvalue:
                                show_reset = True
                        elif isinstance(defvalue, float):
                            wvf = float(wraw)

                            if wvf != defvalue:
                                show_reset = True
                        # String/default fallback
                        elif str(wraw) != str(defvalue):
                            show_reset = True
                    except BaseException:
                        # Parsing failed (e.g., empty when expecting int) -> treat as different
                        show_reset = True

            # Keep prior empty-string default guard
            if (defvalue != "") and show_reset:
                menu.add(
                    text=app.lang("ctx_reset"), command=lambda e: config.reset_one(key)
                )

            if isinstance(defvalue, (int, float)):
                menu.add(
                    text=app.lang("ctx_half"), command=lambda e: self.half_number(key)
                )
                menu.add(
                    text=app.lang("ctx_double"),
                    command=lambda e: self.double_number(key),
                )

    def show_menu_items(
        self,
        key_config: str,
        key_list: str,
        cmd: Callable[..., Any],
        event: Any = None,
        alt_cmd: Callable[..., Any] | None = None,
        target: tk.Widget | None = None,
        mode: str = "normal",
        ignore: list[str] | None = None,
    ) -> None:
        menu = getattr(self, f"{key_list}_menu")

        if not isinstance(menu, Menu):
            return

        if key_config == "input":
            items = inputcontrol.get_history_list()
        else:
            items = files.get_list(key_list)

        items = items[: args.max_list_items]
        widget = self.get_widget(key_config)
        value = ""

        if widget:
            if isinstance(widget, Gettable):
                value = widget.get()

        menu.clear()

        if mode in ["normal", "full"]:
            self.add_common_commands(menu, key_config)

        only_items = mode == "items"

        if items and (mode in ["items", "full"]):
            short = key_config in ["models"]

            utils.fill_recent(
                menu,
                items,
                value,
                cmd=cmd,
                label=not only_items,
                short=short,
                alt_cmd=alt_cmd,
                ignore=ignore,
            )

        if event:
            menu.show(event)
        else:
            wid = target or widget

            if wid:
                menu.show(widget=wid)

    def add_generic_menus(self) -> None:
        def show_menu(key: str, event: Any) -> None:
            if key in ["avatar_user", "avatar_ai", "name_user", "name_ai"]:

                def cmd(s: str) -> None:
                    config.set(key, s)
                    widget = self.get_widget(key)

                    if widget and isinstance(widget, EntryBox):
                        widget.set_text(s)

                def alt_cmd(s: str) -> None:
                    method = getattr(files, f"remove_{key}", None)

                    if method:
                        method(s)

                    self.show_menu_items(
                        key_config=key,
                        key_list=key,
                        cmd=cmd,
                        event=event,
                        alt_cmd=alt_cmd,
                        mode="full",
                    )

                self.show_menu_items(
                    key_config=key,
                    key_list=key,
                    cmd=cmd,
                    event=event,
                    alt_cmd=alt_cmd,
                    mode="full",
                )
            else:
                menu = Menu()
                self.add_common_commands(menu, key)
                menu.show(event)

        def bind_menu(key: str) -> None:
            widget = self.get_widget(key)

            if not widget:
                return

            if key not in ["model", "input"]:
                widget.bind("<Button-3>", lambda e: show_menu(key, e))

        for key in config.defaults():
            bind_menu(key)

    def enable_stop_button(self) -> None:
        if app.exists():
            self.stop_button.set_style("active")

    def disable_stop_button(self) -> None:
        if app.exists():
            self.stop_button.set_style("disabled")

    def enable_close_button(self) -> None:
        if app.exists():
            self.close_button.set_style("normal")

    def disable_close_button(self) -> None:
        if app.exists():
            self.close_button.set_style("disabled")

    def enable_top_button(self) -> None:
        if app.exists():
            self.top_button.set_style("normal")

    def disable_top_button(self) -> None:
        if app.exists():
            self.top_button.set_style("disabled")

    def enable_widget(self, widget: ttk.Widget) -> None:
        widget.state(["!disabled"])  # type: ignore

    def disable_widget(self, widget: ttk.Widget) -> None:
        widget.state(["disabled"])  # type: ignore

    def stop_stream(self) -> None:
        # Script first: stopping the stream wakes up a script waiting on
        # it, and it could start another prompt before being stopped.
        scripts.stop_script()

        models.stop_stream()

    def copy(self, key: str, text: str | None = None) -> None:
        widget = self.get_widget(key)

        if not widget:
            return

        if not isinstance(widget, Gettable):
            return

        if not text:
            text = widget.get()

        utils.copy(text)
        widget.focus_set()

        if config.exists(key):
            config.update(key)

    def paste(self, key: str) -> None:
        widget = self.get_widget(key)

        if (not widget) or (not isinstance(widget, (EntryBox, InputBox, ListBox))):
            return

        if isinstance(widget, (InputBox, ListBox)):
            widget.paste()
            return

        utils.paste(widget)
        widget.focus_end()

        if config.exists(key):
            config.update(key)

    def clear(self, key: str) -> None:
        widget = self.get_widget(key)

        if (not widget) or (not isinstance(widget, (EntryBox, InputBox, ListBox))):
            return

        if isinstance(widget, (InputBox, ListBox)):
            widget.clear()
            return

        widget.clear()
        widget.focus_set()

        if config.exists(key):
            config.update(key)

    def change_number(self, key: str, mode: str) -> None:
        widget = self.get_widget(key)

        if (not widget) or (not isinstance(widget, EntryBox)):
            return

        defvalue = config.get_default(key)
        current = config.get(key)

        if current is None:
            return

        if current == 0:
            return

        if mode == "half":
            num = current / 2
        else:
            num = current * 2

        if isinstance(defvalue, int):
            num = int(num)
        else:
            num = round(num, 2)

        config.set(key, num)

    def half_number(self, key: str) -> None:
        self.change_number(key, "half")

    def double_number(self, key: str) -> None:
        self.change_number(key, "double")

    def find_focused(self) -> bool:
        focused = app.focused()

        if not focused:
            return False

        if isinstance(focused, EntryBox):
            if focused.name == "find":
                return True

        return False

    def esckey(self) -> None:
        from .display import display

        if Dialog.current() or Menu.current_menu:
            return

        if self.find_focused():
            return

        if self.input.get():
            inputcontrol.clear()
            return

        if display.select_active_tab():
            return

        is_scripting = display.current_tab in scripts.running_scripts

        if models.streaming or is_scripting:
            self.stop_stream()
            return

        display.to_bottom()

    def show_context(self) -> None:
        widget = app.focused()

        if widget == self.input:
            inputcontrol.show_context()

    def use_model(self, name: str) -> None:
        modelcontrol.add_model(name)

    def check_move_to_end(self, key: str) -> None:
        if key in ["model"]:
            widget = self.get_widget(key)

            if not widget:
                return

            if not isinstance(widget, EntryBox):
                return

            widget.move_to_end()

    def show_main_menu(self, event: Any = None) -> None:
        from .menumanager import menumanager

        menumanager.main_menu.show(event)

    def show_models_menu(self, event: Any = None) -> None:
        from .menumanager import menumanager

        menumanager.models_menu.show(event)

    def show_tab_menu(self, event: Any = None) -> None:
        from .menumanager import menumanager

        menumanager.tab_menu.show(event)

    def show_more_menu(self, event: Any = None) -> None:
        from .menumanager import menumanager

        menumanager.more_menu.show(event)

    def show_tab_list(self, event: Any = None) -> None:
        from .display import display

        display.show_tab_list(event)

    def show_upload(self) -> None:
        from .upload import upload

        upload.upload_picker()

    def get_dir(self, what: str | None = None, list: str | None = None) -> str | None:
        items = []

        if what:
            items.append(getattr(config, what))

        if list:
            items.extend(files.get_list(list))

        for item in items:
            path = Path(item)

            if path.exists() and path.is_file():
                return str(path.parent)

        return None

    def scroll_up(self) -> None:
        ToolTip.hide_all()
        display.scroll_up(disable_autoscroll=True)

    def scroll_down(self) -> None:
        ToolTip.hide_all()
        display.scroll_down(disable_autoscroll=True)

    def window(self, widget: Any, start_line: int, win: Any) -> None:
        # Get current line count
        last_line = int(widget.index("end - 1c").split(".")[0])

        if start_line > last_line:
            # Add necessary newlines
            newlines_needed = start_line - last_line
            widget.insert("end", "\n" * newlines_needed)

        # Now insert the window at the position
        widget.window_create(f"{start_line}.0", window=win)


widgets: Widgets = Widgets()
