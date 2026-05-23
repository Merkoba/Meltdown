from __future__ import annotations

# Standard
import re
import tkinter as tk
from typing import Any

# Libraries
from spellchecker import SpellChecker
from tkinterdnd2 import DND_TEXT  # type: ignore

# Modules
from .app import app
from .tooltips import ToolTip
from .commands import commands
from .config import config
from .args import args
from .paths import paths
from .dialogs import Dialog, Commands
from .tips import tips
from .utils import utils
from .files import files
from .menus import Menu
from .widgetutils import widgetutils
from .variables import variables
from .filecontrol import filecontrol
from .framedata import FrameData

class InputBox(tk.Text):
    def __init__(self, master: Any, **kwargs: Any) -> None:
        from .changes import Changes

        super().__init__(master, undo=False, wrap=tk.WORD, height=2, **kwargs)

        self.spell = SpellChecker()
        self.configure(font=app.theme.font("entry"))
        self.configure(background=app.theme.entry_background)
        self.configure(foreground=app.theme.entry_foreground)
        self.configure(insertbackground=app.theme.entry_insert)
        self.configure(
            selectbackground=app.theme.entry_selection_background,
            selectforeground=app.theme.entry_selection_foreground,
        )
        self.configure(borderwidth=0, highlightthickness=1)
        self.configure(highlightbackground=app.theme.entry_background)
        self.configure(highlightcolor=app.theme.button_hover_background)

        self.changes = Changes(self)

        # Spell-checking
        self.bind("<KeyRelease>", lambda e: self.check_spelling())
        self.bind("<FocusIn>", lambda e: self.check_spelling())
        self.bind("<Map>", lambda e: self.check_spelling())

    # ------------------------------------------------------------------
    # Spell-checker (ported from TextBox)
    # ------------------------------------------------------------------
    def check_spelling(self) -> None:
        self.tag_remove("misspelled", "1.0", tk.END)
        self.tag_configure(
            "misspelled", underline=True, foreground=app.theme.spellcheck_error
        )

        lines = int(self.index(tk.END).split(".")[0])

        for line_num in range(1, lines):
            line_text = self.get(f"{line_num}.0", f"{line_num}.end")

            for match in re.finditer(r"\b[A-Za-z]+(?:'[A-Za-z]+)?\b", line_text):
                word = match.group()

                if word and len(word) >= config.spellcheck_min_length:
                    if not self.spell.known([word]):
                        start_idx = f"{line_num}.{match.start()}"
                        end_idx = f"{line_num}.{match.end()}"
                        self.tag_add("misspelled", start_idx, end_idx)

    def show_spellcheck_menu(self, event: Any, index: str) -> None:
        range_start_item = self.tag_prevrange("misspelled", f"{index}+1c")

        if not range_start_item:
            return

        range_start = range_start_item[0]
        range_end_item = self.tag_nextrange("misspelled", range_start)

        if not range_end_item:
            return

        range_end = range_end_item[1]
        word = self.get(range_start, range_end)
        suggestions = self.spell.candidates(word)
        menu = Menu()

        if suggestions:
            for suggestion in list(suggestions)[:5]:
                menu.add(
                    suggestion,
                    command=lambda e, start=range_start, end=range_end, s=suggestion: (
                        self.replace_word(start, end, s)
                    ),
                )
        else:
            menu.add("No suggestions", disabled=True)

        menu.show(event)

    def replace_word(self, start: str, end: str, new_word: str) -> None:
        self.delete(start, end)
        self.insert(start, new_word)
        self.check_spelling()
        self.changes.on_change()

    # ------------------------------------------------------------------
    # EntryBox-compatible API used by InputControl
    # ------------------------------------------------------------------
    def get(self, *args: Any, **kwargs: Any) -> str:  # type: ignore[override]
        """Return the whole buffer (stripped) when called with no args,
        otherwise behave like tk.Text.get()."""
        if not args:
            return super().get("1.0", tk.END).strip()
        return super().get(*args, **kwargs)

    def get_text(self) -> str:
        return self.get()

    def set_text(self, text: str, *args: Any, **kwargs: Any) -> None:
        self.delete("1.0", tk.END)
        self.insert("1.0", text)
        self.changes.on_change()

    def clear(self, focus: bool = True) -> None:
        self.set_text("")
        if focus:
            self.focus_set()

    def focus_end(self) -> None:
        self.focus_set()
        self.mark_set(tk.INSERT, tk.END)
        self.see(tk.END)

    def insert_text(self, text: str, *args: Any, **kwargs: Any) -> None:
        self.insert(tk.INSERT, text)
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

    def on_focus_change(self, mode: str) -> None:
        """No-op placeholder for API compatibility with EntryBox."""
        pass

    def check_placeholder(self) -> None:
        pass

class InputControl:
    def __init__(self) -> None:
        self.history_index = -1
        self.input: InputBox
        self.autocomplete: list[str] = []
        self.last_delete_press = 0.0
        self.triggers: dict[str, str] = {}

    def fill(self) -> None:
        from .widgets import widgets

        frame_data = widgets.frame_data_input

        # Input box spans both button rows
        self.input = InputBox(frame_data.frame)
        self.input.grid(row=0, column=0, rowspan=2, sticky="ew", padx=3, pady=3)
        frame_data.do_expand(0)

        widgets.input = self.input
        widgets.input_frame = frame_data.frame
        ToolTip(self.input, tips["input"])

        if args.drag_and_drop:
            self.input.drop_target_register(DND_TEXT)  # type: ignore
            self.input.dnd_bind("<<DropEnter>>", lambda e: "break")  # type: ignore
            self.input.dnd_bind("<<DropLeave>>", lambda e: "break")  # type: ignore
            self.input.dnd_bind("<<Drop>>", self.on_drop)  # type: ignore

        # ---- Container for the two button rows (right side) ----
        btn_box = tk.Frame(frame_data.frame)
        btn_box.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(0, 3))

        # ---- Top Row ----

        top_frm = tk.Frame(btn_box)
        top_frm.pack(fill="x", pady=(3, 2))
        top_fd = FrameData(top_frm)

        self.clear_button = widgetutils.make_button(top_fd, "X", filecontrol.clear)
        ToolTip(self.clear_button, tips["clear_file_button"])

        self.tab_button = widgetutils.make_button(top_fd, "T", filecontrol.pick_tab)
        ToolTip(self.tab_button, tips["tab_file_button"])

        self.recent_files_button = widgetutils.make_button(
            top_fd, "R", lambda: filecontrol.show_recent()
        )

        ToolTip(self.recent_files_button, tips["recent_files_button"])

        self.edit_file_button = widgetutils.make_button(
            top_fd, "W", lambda: filecontrol.edit_file()
        )

        ToolTip(self.edit_file_button, tips["edit_file_button"])

        self.open_file_button = widgetutils.make_button(
            top_fd, "O", lambda: filecontrol.open_file()
        )

        ToolTip(self.open_file_button, tips["open_file_button"])

        self.browse_file_button = widgetutils.make_button(
            top_fd, "Browse", lambda: filecontrol.browse()
        )

        ToolTip(self.browse_file_button, tips["browse_file_button"])

        # ---- Bottom Row ----

        bot_frm = tk.Frame(btn_box)
        bot_frm.pack(fill="x", pady=(2, 3))
        bot_fd = FrameData(bot_frm)

        clear_button = widgetutils.make_button(bot_fd, "x", lambda: self.clear())
        ToolTip(clear_button, tips["clear_input_button"])

        prev_button = widgetutils.make_button(bot_fd, "<", lambda: self.history_up())
        ToolTip(prev_button, tips["prev_button"])

        next_button = widgetutils.make_button(bot_fd, ">", lambda: self.history_down())
        ToolTip(next_button, tips["next_button"])

        recent_button = widgetutils.make_button(
            bot_fd, "R", lambda e: self.show_menu(e, only_items=True)
        )
        ToolTip(recent_button, tips["recent_input_button"])

        file_button = widgetutils.make_button(
            bot_fd, "F", lambda e: app.toggle_frame("file")
        )
        ToolTip(file_button, tips["toggle_file_button"])

        self.write_button = widgetutils.make_button(
            bot_fd, "W", lambda e: self.write()
        )
        ToolTip(self.write_button, tips["write_button"])

        submit_button = widgetutils.make_button(
            bot_fd, "S", lambda: self.submit(scroll=False)
        )
        submit_button.set_bind(
            "<Button-2>", lambda e: self.submit(scroll=False, no_history=True)
        )
        ToolTip(submit_button, tips["submit_button"])

        self.input.bind_mousewheel()

        for trigger in args.triggers:
            self.set_trigger(trigger)

    def bind(self) -> None:
        self.write_button.bind("<Button-2>", lambda e: self.write(True))
        # ---- changed: route right-click through spell-check handler ----
        self.input.bind("<Button-3>", lambda e: self.on_input_right_click(e))

    def on_input_right_click(self, event: Any) -> None:
        """Show spell-check suggestions when over a misspelled word,
        otherwise fall back to the usual input history menu."""
        click_index = self.input.index(f"@{event.x},{event.y}")
        tags = self.input.tag_names(click_index)

        if "misspelled" in tags:
            self.input.show_spellcheck_menu(event, click_index)
        else:
            self.show_menu(event)

    def show_menu(self, event: Any = None, only_items: bool = False) -> None:
        from .widgets import widgets

        def action(text: str) -> None:
            if "\n" in text:
                self.write(text=text)
            else:
                self.set(text)

        def forget(text: str) -> None:
            files.remove_input(text)
            self.show_menu(event, only_items=only_items)

        widgets.show_menu_items(
            "input",
            "inputs",
            lambda s: action(s),
            event,
            alt_cmd=lambda s: forget(s),
            only_items=only_items,
        )

    def focus(self) -> None:
        if Dialog.open():
            return

        self.input.focus_set()
        self.input.on_focus_change("in")

    def apply_history(self, inputs: list[str]) -> None:
        text = inputs[self.history_index]
        self.set(text)
        self.input.focus_end()

    def get_history_list(
        self, force_no_cmds: bool = False, no_multi: bool = False
    ) -> list[str]:
        inputs = files.get_list("inputs")

        if no_multi:
            inputs = [i for i in inputs if ("\n" not in i)]

        if force_no_cmds or (not args.command_history):
            inputs = [i for i in inputs if (not commands.is_command(i))]

        return inputs

    def history_up(self) -> None:
        inputs = self.get_history_list(no_multi=True)

        if not inputs:
            return

        if self.history_index < len(inputs) - 1:
            self.history_index += 1
            self.apply_history(inputs)

    def history_down(self) -> None:
        inputs = self.get_history_list(no_multi=True)

        if not inputs:
            return

        if self.history_index > 0:
            self.history_index -= 1
            self.apply_history(inputs)
        elif self.history_index == 0:
            self.clear()

    def set(self, text: str) -> None:
        self.input.set_text(text)
        self.focus()

    def clear(self) -> None:
        self.input.clear()
        self.reset_history_index()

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
        scroll: bool = True,
        file: str | None = None,
        no_history: bool = False,
        mode: str = "normal",
    ) -> None:
        from .model import model
        from .display import display
        from .widgets import widgets

        if not text:
            text = self.input.get()

        text = text.strip()

        if not tab_id:
            tab_id = display.current_tab

        tab = display.get_tab(tab_id)

        if not tab:
            return

        if not file:
            file = widgets.file.get().strip()

        file = utils.expand_home(file)
        text = self.replace_trigger(text)
        text = variables.replace_variables(text)
        text = utils.replace_keywords(text)

        if not text:
            return

        def add_input() -> None:
            if text and (mode == "normal"):
                files.add_input(text)

        def add_words() -> None:
            if text:
                self.add_words(text)

        if text or file:
            self.clear()
            widgets.file.clear(False)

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

            if model.model_loading:
                return

            prompt = {"text": text, "file": file, "no_history": no_history}

            files.add_system(config.system)
            files.add_model(config.model)

            if file:
                fls = list(filter(None, map(str.strip, file.split(";"))))

                for f in fls:
                    files.add_file(f)

                if args.hide_file_on_submit:
                    filecontrol.hide_frame()

            widgets.show_model()
            model.stream(prompt, tab.tab_id)
        elif scroll:
            display.toggle_scroll()

    def setup(self) -> None:
        path = paths.autocomplete

        if path.exists() and path.is_file():
            try:
                self.autocomplete = files.load(path)
            except BaseException as e:
                utils.error(e)
                self.autocomplete = []
        else:
            self.autocomplete = []

        self.check()

    def check(self) -> None:
        from .display import display

        text = args.input.strip()
        file = args.file.strip()

        if (not text) and (not file):
            return

        tab_id = display.current_tab

        if args.clean_slate:
            is_command = text and commands.is_command(text)

            if not is_command:
                if not display.tab_is_empty(tab_id):
                    tab_id = display.make_tab()

        if not tab_id:
            return

        self.submit(tab_id=tab_id, text=text, file=file)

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
            files.save(paths.autocomplete, self.autocomplete)

    def write(
        self, maxed: bool = False, text: str | None = None, add_line: bool = False
    ) -> None:
        from .textbox import TextBox

        def on_right_click(event: Any, textbox: TextBox) -> None:
            menu = Menu()

            text = textbox.get_text()
            menu.add(text="Copy", command=lambda e: textbox.copy())
            menu.add(text="Paste", command=lambda e: textbox.paste())

            if text:
                menu.add(text="Clear", command=lambda e: textbox.clear())

            inputs = self.get_history_list()
            items = inputs[: args.max_list_items]

            if items:

                def cmd(item: str) -> None:
                    textbox.set_text(item)
                    textbox.focus_end()

                utils.fill_recent(menu, items, text, cmd)

            menu.show(event)

        def action(ans: dict[str, Any]) -> None:
            self.submit(text=ans["text"], scroll=False, no_history=ans["alt"])

        def apply(ans: dict[str, Any]) -> None:
            self.set(ans["textbox"])

        if not text:
            text = self.input.get().strip()

        if text and add_line:
            text += "\n"

        cmds = Commands()
        cmds.add("Apply", apply)
        self.clear()

        Dialog.show_textbox(
            "input",
            "Write an input",
            action,
            on_right_click=on_right_click,
            value=text,
            start_maximized=maxed,
            ok_label="Submit",
            commands=cmds,
        )

    def input_command(self, text: str | None = None, maxed: bool = False) -> None:
        if text:
            self.submit(text=text)
        else:
            self.write(maxed=maxed)

    def paste(self) -> None:
        utils.paste(self.input)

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

    def on_drop(self, event: Any) -> str:
        self.set(event.data)
        return "break"

inputcontrol = InputControl()