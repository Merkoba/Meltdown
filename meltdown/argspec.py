from __future__ import annotations

# Standard
from typing import Any


class DuplicateArgumentError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Duplicate argument: {key}"

    def __str__(self) -> str:
        return self.message


class MissingInfoError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Missing info for argument: {key}"

    def __str__(self) -> str:
        return self.message


class DuplicateInfoError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Duplicate info for argument: {key}"

    def __str__(self) -> str:
        return self.message


class ArgSpec:
    def __init__(self, manifest: dict[str, Any]) -> None:
        self.title = manifest["title"]
        self.version = manifest["version"]
        self.vinfo = f"{self.title} {self.version}"
        self.defaults: dict[str, Any] = {}
        self.arguments: dict[str, Any] = {}
        self.infos: list[str] = []
        self.markdown_choices = ["user", "ai", "both", "none"]
        self.list_choices = ["auto", "never", "always"]
        self.effects_info = 'bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"'
        self.zero = "0 to disable"
        self.formats = "[text, json, markdown, raw]"

        self.languages = [
            "english",
            "spanish",
            "russian",
            "japanese",
            "italian",
            "french",
            "german",
            "chinese",
            "vietnamese",
            "korean",
            "portuguese",
            "turkish",
            "hindi",
            "polish",
            "indonesian",
        ]

        self.add_arguments()

    def add_argument(self, key: str, info: str, **kwargs: Any) -> None:
        if key in self.arguments:
            raise DuplicateArgumentError(key)

        if not info:
            raise MissingInfoError(key)

        if info in self.infos:
            raise DuplicateInfoError(key)

        self.arguments[key] = {
            "help": info,
            **kwargs,
        }

        self.infos.append(info)

    def add_header(self, num: int) -> None:
        self.add_argument(
            f"header_{num}_effects",
            type=str,
            info=f"Effects to apply to headers (Level {num}). {self.effects_info}",
        )

    def add_arguments(self) -> None:
        for i in range(1, 7):
            self.add_header(i)

        self.add_argument(
            "version",
            action="version",
            info="Check the version of the program",
            version=self.vinfo,
        )

        self.add_argument(
            "language",
            type=str,
            info=f"Set the language of the interface: {', '.join(self.languages)}",
        )

        self.add_argument(
            "top_button",
            type=str,
            action="append",
            info="Add a custom button to the top row. Format: 'Label command [color]'. Can be used multiple times",
        )

        self.add_argument(
            "no_separate_logs",
            action="store_false",
            info="Don't use separator in logs",
        )

        self.add_argument(
            "no_separate_uploads",
            action="store_false",
            info="Don't use separator in uploads",
        )

        self.add_argument(
            "no_command_history",
            action="store_false",
            info="Don't include commands when cycling input history",
        )

        self.add_argument(
            "no_scroller_buttons",
            action="store_false",
            info="Don't show left and right scroller buttons",
        )

        self.add_argument(
            "no_clean_names",
            action="store_false",
            info="Don't change names when saving files",
        )

        self.add_argument(
            "no_files_logs",
            action="store_false",
            info="Don't show files in logs",
        )

        self.add_argument(
            "no_files_uploads",
            action="store_false",
            info="Don't show files in uploads",
        )

        self.add_argument(
            "extra_info_logs",
            action="store_true",
            info="Show extra info in logs",
        )

        self.add_argument(
            "extra_info_uploads",
            action="store_true",
            info="Show extra info in uploads",
        )

        self.add_argument(
            "no_quote_used_words",
            action="store_false",
            info="Don't add quotes to used words",
        )

        self.add_argument(
            "no_tabs_wheel",
            action="store_false",
            info="Don't enable mousewheel events on the tabs bar",
        )

        self.add_argument(
            "no_shorten_paths",
            action="store_false",
            info="Don't shorten paths like model file names",
        )

        self.add_argument(
            "no_display_wheel",
            action="store_false",
            info="Don't enable mousewheel events on the display",
        )

        self.add_argument(
            "no_tooltips",
            action="store_false",
            info="Don't show tooltips",
        )

        self.add_argument(
            "no_name_menu",
            action="store_false",
            info="Don't show a menu when clicking the user names",
        )

        self.add_argument(
            "no_word_menu",
            action="store_false",
            info="Don't show a menu when clicking special words",
        )

        self.add_argument(
            "no_email_menu",
            action="store_false",
            info="Don't show a menu when clicking emails",
        )

        self.add_argument(
            "no_url_menu",
            action="store_false",
            info="Don't show a menu when clicking URLs",
        )

        self.add_argument(
            "no_link_menu",
            action="store_false",
            info="Don't show a menu when clicking links",
        )

        self.add_argument(
            "no_path_menu",
            action="store_false",
            info="Don't show a menu when clicking paths",
        )

        self.add_argument(
            "no_list_menu",
            action="store_false",
            info="Don't show a menu when clicking list chars",
        )

        self.add_argument(
            "no_scrollbars",
            action="store_false",
            info="Don't show scrollbars",
        )

        self.add_argument(
            "no_colors",
            action="store_false",
            info="Don't show user colors",
        )

        self.add_argument(
            "no_avatars",
            action="store_false",
            info="Don't show user avatars",
        )

        self.add_argument(
            "no_names",
            action="store_false",
            info="Don't show user names",
        )

        self.add_argument(
            "no_keyboard",
            action="store_false",
            info="Disable keyboard shortcuts",
        )

        self.add_argument(
            "no_taps",
            action="store_false",
            info="Disable double ctrl taps",
        )

        self.add_argument(
            "wrap_tabs",
            action="store_true",
            info="Enable tab wrapping",
        )

        self.add_argument(
            "no_wrap_menus",
            action="store_false",
            info="Disable menu wrapping",
        )

        self.add_argument(
            "no_tabs",
            action="store_false",
            info="Don't show the tab bar",
        )

        self.add_argument(
            "no_empty",
            action="store_false",
            info="Don't save empty conversations",
        )

        self.add_argument(
            "no_bottom",
            action="store_false",
            info="Don't show the Bottom button",
        )

        self.add_argument(
            "no_bottom_autohide",
            action="store_false",
            info="Don't autohide the Bottom button",
        )

        self.add_argument(
            "no_reorder",
            action="store_false",
            info="Disable tab reordering by dragging",
        )

        self.add_argument(
            "no_tab_highlight",
            action="store_false",
            info="Don't highlight the tab when streaming",
        )

        self.add_argument(
            "no_limit_tokens",
            action="store_false",
            info="Don't limit the tokens in the prompt",
        )

        self.add_argument(
            "no_commands",
            action="store_false",
            info="Disable commands when typing on the input",
        )

        self.add_argument(
            "no_intro",
            action="store_false",
            info="Don't print the intro in conversations",
        )

        self.add_argument(
            "no_header",
            action="store_false",
            info="Don't print the header in conversations",
        )

        self.add_argument(
            "no_disable_buttons",
            action="store_false",
            info="Don't disable buttons based on state",
        )

        self.add_argument(
            "no_clean_slate",
            action="store_false",
            info="Don't make a new tab when starting with an input",
        )

        self.add_argument(
            "no_model_feedback",
            action="store_false",
            info="Don't show model feedback when loading",
        )

        self.add_argument(
            "no_log_feedback",
            action="store_false",
            info="Don't show feedback when saving logs",
        )

        self.add_argument(
            "no_emojis",
            action="store_false",
            info="Don't use emojis",
        )

        self.add_argument(
            "no_input_memory",
            action="store_false",
            info="Don't remember input words",
        )

        self.add_argument(
            "no_write_button",
            action="store_false",
            info="Don't show the textbox button",
        )

        self.add_argument(
            "no_wrap_textbox",
            action="store_false",
            info="Don't wrap the textbox text",
        )

        self.add_argument(
            "no_log_errors",
            action="store_false",
            info="Don't log error messages to a file",
        )

        self.add_argument(
            "no_time",
            action="store_false",
            info="Don't show the loading time at startup",
        )

        self.add_argument(
            "no_gestures",
            action="store_false",
            info="Don't enable mouse gestures",
        )

        self.add_argument(
            "no_increment_logs",
            action="store_false",
            info="Always use the file name, don't increment with numbers",
        )

        self.add_argument(
            "no_confirm_close",
            action="store_false",
            info="No need to confirm closing tabs",
        )

        self.add_argument(
            "no_confirm_clear",
            action="store_false",
            info="No need to confirm clearing conversations",
        )

        self.add_argument(
            "no_confirm_delete",
            action="store_false",
            info="No need to confirm deleting items",
        )

        self.add_argument(
            "no_auto_bottom",
            action="store_false",
            info="Don't scroll to the bottom when loading tabs",
        )

        self.add_argument(
            "no_auto_scroll",
            action="store_false",
            info="Don't scroll to the bottom as new text arrives",
        )

        self.add_argument(
            "no_auto_scroll_anchor",
            action="store_false",
            info="Don't stop auto-scrolling when the response reaches the top of the viewport",
        )

        self.add_argument(
            "auto_scroll_response",
            action="store_true",
            info="Scroll to the response point when thinking is done",
        )

        self.add_argument(
            "no_fill_prompt",
            action="store_false",
            info="Don't fill the text input prompt in some cases when empty",
        )

        self.add_argument(
            "no_keywords",
            action="store_false",
            info="Don't do keyword replacements like ((now))",
        )

        self.add_argument(
            "no_auto_name",
            action="store_false",
            info="Don't auto-name tabs based on input",
        )

        self.add_argument(
            "no_tab_double_click",
            action="store_false",
            info="Open new tabs on double click",
        )

        self.add_argument(
            "no_labels",
            action="store_false",
            info="Don't show the labels",
        )

        self.add_argument(
            "no_syntax_highlighting",
            action="store_false",
            info="Don't apply syntax highlighting to snippets",
        )

        self.add_argument(
            "no_autoscroll",
            action="store_false",
            info="Don't show the auto-scroll button",
        )

        self.add_argument(
            "no_dim",
            action="store_false",
            info="Don't dim the display when dialogs or menus are open",
        )

        self.add_argument(
            "tab_scroll_change",
            action="store_true",
            info="Change tabs when using the scroller buttons of the tab bar",
        )

        self.add_argument(
            "tab_wheel_change",
            action="store_true",
            info="Change tabs when using the mousewheel on the tab bar",
        )

        self.add_argument(
            "concat_logs",
            action="store_true",
            info="Concat logs when saving multiple conversations",
        )

        self.add_argument(
            "ascii_logs",
            action="store_true",
            info="Escape non-ascii chars in json logs",
        )

        self.add_argument(
            "use_both",
            action="store_true",
            info="Use user and AI text when using items",
        )

        self.add_argument(
            "open_on_log",
            action="store_true",
            info="Open program automatically on log",
        )

        self.add_argument(
            "separators",
            action="store_true",
            info="Show separators between items",
        )

        self.add_argument(
            "console",
            action="store_true",
            info="Enable the interactive console",
        )

        self.add_argument(
            "temporary",
            action="store_true",
            info="Don't save the session",
        )

        self.add_argument(
            "clean",
            action="store_true",
            info="Don't load the session at startup",
        )

        self.add_argument(
            "no_avatars_logs",
            action="store_false",
            info="Don't show avatars in logs",
        )

        self.add_argument(
            "no_avatars_uploads",
            action="store_false",
            info="Don't show avatars in uploads",
        )

        self.add_argument(
            "no_pdf_prompts",
            action="store_false",
            info="Don't include user prompts in PDF",
        )

        self.add_argument(
            "no_pdf_details",
            action="store_false",
            info="Don't include details in PDF",
        )

        self.add_argument(
            "no_pdf_feedback",
            action="store_false",
            info="Don't show feedback on PDF",
        )

        self.add_argument(
            "pdf_thoughts",
            action="store_true",
            info="Include thoughts in PDF",
        )

        self.add_argument(
            "no_pdf_open",
            action="store_false",
            info="Don't open PDF automatically",
        )

        self.add_argument(
            "durations",
            action="store_true",
            info="Show the amount of seconds that took to produce a response",
        )

        self.add_argument(
            "item_numbers",
            action="store_true",
            info="Add numbers to each message",
        )

        self.add_argument(
            "scroll_percentage",
            action="store_true",
            info="Show scroll percentage on the Go To Bottom button",
        )

        self.add_argument(
            "scroll_percentage_reverse",
            action="store_true",
            info="Show scroll percentage on the Go To Bottom button (reversed)",
        )

        self.add_argument(
            "display_mode",
            action="store_true",
            info="Only show the display. This is a preset that sets other arguments",
        )

        self.add_argument(
            "compact",
            action="store_true",
            info="Start in compact mode",
        )

        self.add_argument(
            "no_exit",
            action="store_true",
            info="Disable exit commands",
        )

        self.add_argument(
            "force",
            action="store_true",
            info="Allow opening multiple instances",
        )

        self.add_argument(
            "no_confirm_exit",
            action="store_false",
            info="Don't show confirm exit dialog",
        )

        self.add_argument(
            "compact_top",
            action="store_true",
            info="Hide the top frame in compact mode",
        )

        self.add_argument(
            "compact_details_1",
            action="store_true",
            info="Hide the first details frame in compact mode",
        )

        self.add_argument(
            "compact_details_2",
            action="store_true",
            info="Hide the second details frame in compact mode",
        )

        self.add_argument(
            "compact_input",
            action="store_true",
            info="Hide the input frame in compact mode",
        )

        self.add_argument(
            "maximize",
            action="store_true",
            info="Maximize the window on start",
        )

        self.add_argument(
            "tab_numbers",
            action="store_true",
            info="Show numbers in the tab bar",
        )

        self.add_argument(
            "alt_palette",
            action="store_true",
            info="Show commands instead of descriptions in the palette",
        )

        self.add_argument(
            "console_vi",
            action="store_true",
            info="Use vi mode in the console",
        )

        self.add_argument(
            "tabs_always",
            action="store_true",
            info="Always show the tab bar even if only one tab",
        )

        self.add_argument(
            "verbose",
            action="store_true",
            info="Make the model verbose when streaming",
        )

        self.add_argument(
            "quiet",
            action="store_true",
            info="Don't show some messages",
        )

        self.add_argument(
            "listen",
            action="store_true",
            info="Listen for changes to the stdin file",
        )

        self.add_argument(
            "sticky",
            action="store_true",
            info="Make the window always on top",
        )

        self.add_argument(
            "short_labels",
            action="store_true",
            info="Use the short version of labels",
        )

        self.add_argument(
            "short_buttons",
            action="store_true",
            info="Use the short version of buttons",
        )

        self.add_argument(
            "errors",
            action="store_true",
            info="Show error messages",
        )

        self.add_argument(
            "tab_tooltip_length",
            type=int,
            info="Max length for tab tooltips",
        )

        self.add_argument(
            "border_size",
            type=int,
            info="The size of the border",
        )

        self.add_argument(
            "autoscroll_delay",
            type=int,
            info="The delay in ms for each auto scroll tick",
        )

        self.add_argument(
            "console_height",
            type=int,
            info="Reserve these number of rows for the console",
        )

        self.add_argument(
            "width",
            type=int,
            info="Width of the window",
        )

        self.add_argument(
            "height",
            type=int,
            info="Height of the window",
        )

        self.add_argument(
            "max_tabs",
            type=int,
            info=f"Max number of tabs to keep open. {self.zero}",
        )

        self.add_argument(
            "max_tab_width",
            type=int,
            info="Max number of characters to show in a tab name",
        )

        self.add_argument(
            "ordered_char",
            type=str,
            info="Character to use on ordered lists",
        )

        self.add_argument(
            "unordered_char",
            type=str,
            info="Character to use on unordered lists",
        )

        self.add_argument(
            "config",
            type=str,
            info="Name or path of a config file to use",
        )

        self.add_argument(
            "session",
            type=str,
            info="Name or path of a session file to use",
        )

        self.add_argument(
            "on_log",
            type=str,
            info="Program to execute when saving any log file",
        )

        self.add_argument(
            "on_log_text",
            type=str,
            info="Program to execute when saving a text log file",
        )

        self.add_argument(
            "on_log_json",
            type=str,
            info="Program to execute when saving a JSON log file",
        )

        self.add_argument(
            "on_log_markdown",
            type=str,
            info="Program to execute when saving a markdown log file",
        )

        self.add_argument(
            "log_signal",
            type=str,
            info="Signal to run when saving any log file",
        )

        self.add_argument(
            "max_text_insert",
            type=int,
            info=f"Max length of text to insert to the output. {self.zero}",
        )

        self.add_argument(
            "log_signal_text",
            type=str,
            info="Signal to run when saving a text log file",
        )

        self.add_argument(
            "log_signal_json",
            type=str,
            info="Signal to run when saving a json log file",
        )

        self.add_argument(
            "log_signal_markdown",
            type=str,
            info="Signal to run when saving a markdown log file",
        )

        self.add_argument(
            "on_copy",
            type=str,
            info="Command to execute when copying text",
        )

        self.add_argument(
            "file",
            type=str,
            action="append",
            info="Path to a file to use at startup. Can be used multiple times",
        )

        self.add_argument(
            "fourget_instance",
            type=str,
            action="append",
            info="4get instance to use for search. Can be used multiple times",
        )

        self.add_argument(
            "f1",
            type=str,
            info="Command to assign to the F1 key",
        )

        self.add_argument(
            "f2",
            type=str,
            info="Command to assign to the F2 key",
        )

        self.add_argument(
            "f3",
            type=str,
            info="Command to assign to the F3 key",
        )

        self.add_argument(
            "f4",
            type=str,
            info="Command to assign to the F4 key",
        )

        self.add_argument(
            "f5",
            type=str,
            info="Command to assign to the F5 key",
        )

        self.add_argument(
            "f6",
            type=str,
            info="Command to assign to the F6 key",
        )

        self.add_argument(
            "f7",
            type=str,
            info="Command to assign to the F7 key",
        )

        self.add_argument(
            "f8",
            type=str,
            info="Command to assign to the F8 key",
        )

        self.add_argument(
            "f9",
            type=str,
            info="Command to assign to the F9 key",
        )

        self.add_argument(
            "f10",
            type=str,
            info="Command to assign to the F10 key",
        )

        self.add_argument(
            "f11",
            type=str,
            info="Command to assign to the F11 key",
        )

        self.add_argument(
            "f12",
            type=str,
            info="Command to assign to the F12 key",
        )

        self.add_argument(
            "shift_f1",
            type=str,
            info="Command to assign to the Shift + F1 key",
        )

        self.add_argument(
            "shift_f2",
            type=str,
            info="Command to assign to the Shift + F2 key",
        )

        self.add_argument(
            "shift_f3",
            type=str,
            info="Command to assign to the Shift + F3 key",
        )

        self.add_argument(
            "shift_f4",
            type=str,
            info="Command to assign to the Shift + F4 key",
        )

        self.add_argument(
            "shift_f5",
            type=str,
            info="Command to assign to the Shift + F5 key",
        )

        self.add_argument(
            "shift_f6",
            type=str,
            info="Command to assign to the Shift + F6 key",
        )

        self.add_argument(
            "shift_f7",
            type=str,
            info="Command to assign to the Shift + F7 key",
        )

        self.add_argument(
            "shift_f8",
            type=str,
            info="Command to assign to the Shift + F8 key",
        )

        self.add_argument(
            "shift_f9",
            type=str,
            info="Command to assign to the Shift + F9 key",
        )

        self.add_argument(
            "shift_f10",
            type=str,
            info="Command to assign to the Shift + F10 key",
        )

        self.add_argument(
            "shift_f11",
            type=str,
            info="Command to assign to the Shift + F11 key",
        )

        self.add_argument(
            "shift_f12",
            type=str,
            info="Command to assign to the Shift + F12 key",
        )

        self.add_argument(
            "input",
            type=str,
            info="Prompt the AI automatically with this input when starting the program",
        )

        self.add_argument(
            "uselink",
            type=str,
            action="append",
            info="Add a custom uselink to the intro",
        )

        self.add_argument(
            "filelink",
            type=str,
            info="Chars to use as filelink delimeters",
        )

        self.add_argument(
            "commandlink",
            type=str,
            info="Chars to use as commandlink delimeters",
        )

        self.add_argument(
            "scriptlink",
            type=str,
            info="Chars to use as scriptlink delimeters",
        )

        self.add_argument(
            "tablink",
            type=str,
            info="Chars to use as tablink delimeters",
        )

        self.add_argument(
            "promptlink",
            type=str,
            info="Chars to use as promptlink delimeters",
        )

        self.add_argument(
            "alias",
            type=str,
            action="append",
            info='Define an alias to run commands. Format is "[name] [commands]"',
        )

        self.add_argument(
            "trigger",
            type=str,
            action="append",
            info='Convert this exact text to something else. Format is "[trigger] = [value]"',
        )

        self.add_argument(
            "task",
            type=str,
            action="append",
            info='Define a task to run periodically. Format is "[seconds] [commands] [/now (optional)]',
        )

        self.add_argument(
            "custom_prompt",
            type=str,
            action="append",
            info='Custom prompts to use in the word menu. Format is "[word] = what is ((words))?"',
        )

        self.add_argument(
            "gestures_threshold",
            type=int,
            info="Threshold in pixels for mouse gestures",
        )

        self.add_argument(
            "gestures_left",
            type=str,
            info="Command to execute on left gesture",
        )

        self.add_argument(
            "gestures_right",
            type=str,
            info="Command to execute on right gesture",
        )

        self.add_argument(
            "gestures_up",
            type=str,
            info="Command to execute on up gesture",
        )

        self.add_argument(
            "gestures_down",
            type=str,
            info="Command to execute on down gesture",
        )

        self.add_argument(
            "scroll_pixels",
            type=int,
            info="How many pixels to scroll the display up or down",
        )

        self.add_argument(
            "no_smooth_scroll",
            action="store_false",
            info="Don't smoothly scroll instead of jumping pixels",
        )

        self.add_argument(
            "no_smooth_autoscroll",
            action="store_false",
            info="Don't use smooth scrolling for autoscroll",
        )

        self.add_argument(
            "smart_scroll",
            action="store_true",
            info="Scroll by whole lines instead of pixels for a cleaner view",
        )

        self.add_argument(
            "smart_scroll_lines",
            type=int,
            info="Number of lines to use for the smart scroll",
        )

        self.add_argument(
            "auto_name_length",
            type=int,
            info="Max char length for auto tab names",
        )

        self.add_argument(
            "old_tabs_minutes",
            type=int,
            info="Consider a tab old after these minutes (using last modified date)",
        )

        self.add_argument(
            "max_list_items",
            type=int,
            info="Max number of items in context menu lists",
        )

        self.add_argument(
            "list_item_width",
            type=int,
            info="Max characters for the text of list items",
        )

        self.add_argument(
            "drag_threshold",
            type=int,
            info="The higher the number the less sensitive the tab dragging will be",
        )

        self.add_argument(
            "delay",
            type=float,
            info="Delay in seconds between each print when streaming",
        )

        self.add_argument(
            "format_pause",
            type=float,
            info="Seconds to pause Markdown parsing after manual scrolling",
        )

        self.add_argument(
            "command_prefix",
            type=str,
            info="Character used to prefix commands like /",
        )

        self.add_argument(
            "andchar",
            type=str,
            info="Character used to join commands like &",
        )

        self.add_argument(
            "autorun",
            type=str,
            info="Run this command at startup",
        )

        self.add_argument(
            "help_prompt",
            type=str,
            info="What text to use for the help prompt",
        )

        self.add_argument(
            "explain_prompt",
            type=str,
            info="What text to use for the explain prompt",
        )

        self.add_argument(
            "new_prompt",
            type=str,
            info="What text to use for the new prompt",
        )

        self.add_argument(
            "elaborate_prompt",
            type=str,
            info="What text to use for the elaborate prompt",
        )

        self.add_argument(
            "like_prompt",
            type=str,
            info="What text to use for the like reaction prompt",
        )

        self.add_argument(
            "dislike_prompt",
            type=str,
            info="What text to use for the dislike reaction prompt",
        )

        self.add_argument(
            "role_user_text",
            type=str,
            info="Text to show for the user role label",
        )

        self.add_argument(
            "role_assistant_text",
            type=str,
            info="Text to show for the assistant role label",
        )

        self.add_argument(
            "role_system_text",
            type=str,
            info="Text to show for the system role label",
        )

        self.add_argument(
            "input_memory_min",
            type=int,
            info="Minimum number of characters for input words to be remembered",
        )

        self.add_argument(
            "input_memory_max",
            type=int,
            info="Maximum number of characters for input words to be remembered",
        )

        self.add_argument(
            "input_memory_max_items",
            type=int,
            info="Maximum number of input memory items to remember",
        )

        self.add_argument(
            "list_item_max_length",
            type=int,
            info="Maximum length of the text of list items",
        )

        self.add_argument(
            "listen_file",
            type=str,
            info="Path to the file for the listener. By default it uses /tmp/mlt_[program].input",
        )

        self.add_argument(
            "commandoc",
            type=str,
            info="Make the commandoc and save it on this path",
        )

        self.add_argument(
            "argumentdoc",
            type=str,
            info="Make the argumentdoc and save it on this path",
        )

        self.add_argument(
            "keyboardoc",
            type=str,
            info="Make the keyboardoc and save it on this path",
        )

        self.add_argument(
            "scriptdoc",
            type=str,
            info="Make the scriptdoc and save it on this path",
        )

        self.add_argument(
            "after_stream",
            type=str,
            info="Execute this command after streaming a response",
        )

        self.add_argument(
            "markdown",
            type=str,
            choices=["user", "ai", "both", "none"],
            info="Define where to apply markdown formatting",
        )

        self.add_argument(
            "browser",
            type=str,
            info="Open links with this browser",
        )

        self.add_argument(
            "file_manager",
            type=str,
            info="Open files with this file manager",
        )

        self.add_argument(
            "font_diff",
            type=int,
            info="Add or subtract this from font sizes",
        )

        self.add_argument(
            "menu_font_diff",
            type=int,
            info="Add or subtract this from menu font sizes",
        )

        self.add_argument(
            "dialog_title_font_diff",
            type=int,
            info="Add or subtract this from dialog title font sizes",
        )

        self.add_argument(
            "snippets_font",
            type=str,
            info="The font to use in snippets",
        )

        self.add_argument(
            "program_text",
            type=str,
            info="Use this program as default for the prog text command",
        )

        self.add_argument(
            "program_json",
            type=str,
            info="Use this program as default for the prog json command",
        )

        self.add_argument(
            "program_markdown",
            type=str,
            info="Use this program as default for the prog markdown command",
        )

        self.add_argument(
            "program",
            type=str,
            info="Use this program as default for the progtext and progjson commands",
        )

        self.add_argument(
            "emoji_storage",
            type=str,
            info="Emoji to show when saving a log",
        )

        self.add_argument(
            "name_mode",
            type=str,
            choices=["random", "noun", "empty"],
            info="What mode to use when naming new tabs",
        )

        self.add_argument(
            "arrow_mode",
            type=str,
            choices=["history", "scroll"],
            info="What to do on up and down arrows",
        )

        self.add_argument(
            "summarize_prompt",
            type=str,
            info="The instruction to tell the AI to summarize a conversation",
        )

        self.add_argument(
            "summarize_model",
            type=str,
            info="Force a specific model when using the Summarize feature",
        )

        self.add_argument(
            "markdown_table",
            type=str,
            info="Markdown mode for tables",
        )

        self.add_argument(
            "markdown_snippets",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for snippets",
        )

        self.add_argument(
            "markdown_ordered",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for ordered lists",
        )

        self.add_argument(
            "markdown_unordered",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for unordered lists",
        )

        self.add_argument(
            "markdown_italic_asterisk",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for italic with one asterisk",
        )

        self.add_argument(
            "markdown_italic_underscore",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for italic with one underscore",
        )

        self.add_argument(
            "markdown_bold_asterisk",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for bold with asterisk",
        )

        self.add_argument(
            "markdown_bold_underscore",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for bold with underscores",
        )

        self.add_argument(
            "markdown_tablink",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for text between tab markers",
        )

        self.add_argument(
            "markdown_scriptlink",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for text between script markers",
        )

        self.add_argument(
            "markdown_highlight",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for highlights",
        )

        self.add_argument(
            "markdown_quote",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for quotes",
        )

        self.add_argument(
            "markdown_email",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for emails",
        )

        self.add_argument(
            "markdown_url",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for URLs",
        )

        self.add_argument(
            "markdown_filelink",
            type=str,
            choices=self.markdown_choices,
            info="Where to parse filelink",
        )

        self.add_argument(
            "markdown_commandlink",
            type=str,
            choices=self.markdown_choices,
            info="Where to parse commandlink",
        )

        self.add_argument(
            "markdown_promptlink",
            type=str,
            choices=self.markdown_choices,
            info="Where to parse promptlink",
        )

        self.add_argument(
            "markdown_link",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for links like [Click here](https://example.com)",
        )

        self.add_argument(
            "markdown_path",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for paths",
        )

        self.add_argument(
            "markdown_header",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for headers",
        )

        self.add_argument(
            "markdown_separator",
            type=str,
            choices=self.markdown_choices,
            info="Markdown mode for separators",
        )

        self.add_argument(
            "markdown_join",
            type=str,
            info="Join multiple lines into a single line separated by a char",
        )

        self.add_argument(
            "markdown_clean",
            type=str,
            info="Collapse multiple empty lines into one",
        )

        self.add_argument(
            "markdown_think",
            type=str,
            info="Add effects to think tokens",
        )

        self.add_argument(
            "markdown_roles",
            type=str,
            info="Add effects to role tokens",
        )

        self.add_argument(
            "on_shift_middle_click",
            type=str,
            info="Commands to run when shift middle clicking the display",
        )

        self.add_argument(
            "on_ctrl_middle_click",
            type=str,
            info="Commands to run when ctrl middle clicking the display",
        )

        self.add_argument(
            "on_ctrl_shift_middle_click",
            type=str,
            info="Commands to run when ctrl shift middle clicking the display",
        )

        self.add_argument(
            "profile",
            type=str,
            info="The profile to save the files",
        )

        self.add_argument(
            "border_color",
            type=str,
            info="The color of the border around the window",
        )

        self.add_argument(
            "title",
            type=str,
            info="Use a specific title for the window",
        )

        self.add_argument(
            "icon",
            type=str,
            info="Use a specific icon for the window. png or gif",
        )

        self.add_argument(
            "portrait",
            type=str,
            info="Path to an image for the portrait of the AI",
        )

        self.add_argument(
            "ordered_spacing",
            type=str,
            choices=self.list_choices,
            info="How to space between ordered list items",
        )

        self.add_argument(
            "unordered_spacing",
            type=str,
            choices=self.list_choices,
            info="How to space between unordered list items",
        )

        self.add_argument(
            "response_file",
            type=str,
            info="Save the latest response to this file",
        )

        self.add_argument(
            "llama_server",
            type=str,
            info="URL for the llama server API",
        )

        self.add_argument(
            "response_program",
            type=str,
            info="Run a program with the latest response as the argument",
        )

        self.add_argument(
            "use_program",
            type=str,
            info="Run a program with the selected item's response as the argument",
        )

        self.add_argument(
            "taps_command",
            type=str,
            info="What command to run on double taps",
        )

        self.add_argument(
            "theme",
            type=str,
            choices=[
                "blue",
                "red",
                "green",
                "purple",
                "yellow",
                "grey",
                "contrast",
                "light",
            ],
            info="What color theme to use",
        )

        self.add_argument(
            "tablink_effects",
            type=str,
            info=f"Effects to apply to tab text. {self.effects_info}",
        )

        self.add_argument(
            "bold_effects",
            type=str,
            info=f"Effects to apply to bold text. {self.effects_info}",
        )

        self.add_argument(
            "italic_effects",
            type=str,
            info=f"Effects to apply to italic text. {self.effects_info}",
        )

        self.add_argument(
            "promptlink_effects",
            type=str,
            info=f"Effects to apply to promptlinks. {self.effects_info}",
        )

        self.add_argument(
            "filelink_effects",
            type=str,
            info=f"Effects to apply to file links. {self.effects_info}",
        )

        self.add_argument(
            "commandlink_effects",
            type=str,
            info=f"Effects to apply to command links. {self.effects_info}",
        )

        self.add_argument(
            "highlight_effects",
            type=str,
            info=f"Effects to apply to highlight text. {self.effects_info}",
        )

        self.add_argument(
            "highlight_2_effects",
            type=str,
            info=f"Effects to apply to highlighted text through the Highlight action. {self.effects_info}",
        )

        self.add_argument(
            "quote_effects",
            type=str,
            info=f"Effects to apply to quote text. {self.effects_info}",
        )

        self.add_argument(
            "table_effects",
            type=str,
            info=f"Effects to apply to tables. {self.effects_info}",
        )

        self.add_argument(
            "list_effects",
            type=str,
            info=f"Effects to apply to list characters on the left. {self.effects_info}",
        )

        self.add_argument(
            "email_effects",
            type=str,
            info=f"Effects to apply to emails. {self.effects_info}",
        )

        self.add_argument(
            "url_effects",
            type=str,
            info=f"Effects to apply to URL text. {self.effects_info}",
        )

        self.add_argument(
            "link_effects",
            type=str,
            info=f"Effects to apply to links. {self.effects_info}",
        )

        self.add_argument(
            "path_effects",
            type=str,
            info=f"Effects to apply to path text. {self.effects_info}",
        )

        self.add_argument(
            "scriptlink_effects",
            type=str,
            info=f"Effects to apply to scriptlinks. {self.effects_info}",
        )

        self.add_argument(
            "mouse_scroll",
            action="store_true",
            info="Scroll lists by simply focusing items with the mouse",
        )

        self.add_argument(
            "thinking_text",
            type=str,
            info="Text to show temporarily while the AI is thinking",
        )

        self.add_argument(
            "generating_text",
            type=str,
            info="Text to show temporarily while the AI is generating",
        )

        self.add_argument(
            "media_dir",
            type=str,
            info="Where to save media",
        )

        self.add_argument(
            "logs_dir",
            type=str,
            info="Where to save the logs",
        )

        self.add_argument(
            "documents_dir",
            type=str,
            info="Where to save documents",
        )

        self.add_argument(
            "images_dir",
            type=str,
            info="Where to save generated images",
        )

        self.add_argument(
            "scripts_dir",
            type=str,
            info="Where the scripts are located",
        )

        self.add_argument(
            "stash_dir",
            type=str,
            info="Where the stash is located",
        )

        self.add_argument(
            "log_name_user",
            type=str,
            info="Name to use for the user name in logs",
        )

        self.add_argument(
            "log_name_ai",
            type=str,
            info="Name to use for the AI name in logs",
        )

        self.add_argument(
            "upload_name_user",
            type=str,
            info="Name to use for the user name on uploads",
        )

        self.add_argument(
            "upload_name_ai",
            type=str,
            info="Name to use for the AI name on uploads",
        )

        self.add_argument(
            "upload_format",
            type=str,
            info=f"Default upload format to use directly {self.formats}",
        )

        self.add_argument(
            "upload_title",
            type=str,
            info="Default upload title to use directly",
        )

        self.add_argument(
            "no_upload_prompts",
            action="store_false",
            info="Don't include the user prompts in the uploads",
        )

        self.add_argument(
            "upload_thoughts",
            action="store_true",
            info="Include the thoughts in the uploads",
        )

        self.add_argument(
            "generic_names_logs",
            action="store_true",
            info="Show generic names in logs, like User and AI",
        )

        self.add_argument(
            "generic_names_uploads",
            action="store_true",
            info="Show generic names in uploads, like User and AI",
        )

        self.add_argument(
            "signals",
            type=str,
            info="""Path to a file that defines the available signals.

A signals file can look like this:

{
    "test": {
        "url": "https://test.com/submit",
        "method": "POST",
        "format": "text",
        "items": "all",
        "content": "status",
        "length": 500,
        "single": true,
        "data": {
            "username": "melt",
            "key": "someAuthKey"
        }
    }
}""",
        )

        self.add_argument(
            "config_dir",
            type=str,
            info="Path for the config files",
        )

        self.add_argument(
            "data_dir",
            type=str,
            info="Path for the data files",
        )

        self.add_argument(
            "border_effect",
            action="store_true",
            info="Change the border color when streaming responses",
        )

        self.add_argument(
            "border_effect_color",
            type=str,
            info="The color of the border effect",
        )

        self.add_argument(
            "argfile",
            type=str,
            info="Path to a file that overrides the arguments. It also checks ~/.config/meltdown/args.json",
        )

        self.add_argument(
            "max_items",
            type=int,
            info="Max number of items a conversation can have",
        )

        self.add_argument(
            "var",
            type=str,
            action="append",
            info='Add an input variable. Like "x = the world"',
        )

        self.add_argument(
            "variable_prefix",
            type=str,
            info="The prefix used for variables. For example $ in $name",
        )

        self.add_argument(
            "no_keep_empty_tab",
            action="store_false",
            info="Allow new tabs to be opened when the last one is empty",
        )

        self.add_argument(
            "join_lines_char",
            type=str,
            info="The character used to join the lines",
        )

        self.add_argument(
            "delimiter",
            type=str,
            info="The separator between the names and the message",
        )

        self.add_argument(
            "no_autoscroll_interrupt",
            action="store_false",
            info="Don't stop auto scroll on manual scrolling",
        )

        self.add_argument(
            "test",
            type=str,
            info="Run a specific test",
        )

        self.add_argument(
            "pin_icon",
            type=str,
            info="The icon to use on pinned tabs",
        )

        self.add_argument(
            "auto_sort_pins",
            action="store_true",
            info="Sort the pins to the start automatically",
        )

        self.add_argument(
            "image_size",
            type=str,
            info="The size to use for images. 1024x1024 might be the minimum",
        )

        self.add_argument(
            "image_quality",
            type=str,
            info="The image quality. i.e low, medium, high, or auto",
        )

        self.add_argument(
            "image_model",
            type=str,
            info="The model used for image generation",
        )

        self.add_argument(
            "auto_title",
            action="store_true",
            info="Generate tab titles automatically",
        )

        self.add_argument(
            "title_model",
            type=str,
            info="The model used for title generation",
        )

        self.add_argument(
            "auto_program",
            action="store_true",
            info="Run a program automatically after a response",
        )

        self.add_argument(
            "crop_user",
            type=int,
            info=f"Crop long user prompts to these characters. {self.zero}",
        )

        self.add_argument(
            "explain_sample",
            type=int,
            info="When using the 'Explain' button on snippets, how much of the snippet should be used in the prompt",
        )

        self.add_argument(
            "markdown_think_start",
            type=str,
            info="The text that replaces the <think> token",
        )

        self.add_argument(
            "markdown_think_end",
            type=str,
            info="The text that replaces the </think> token",
        )

        self.add_argument(
            "reverse_tablist",
            action="store_true",
            info="Reverse the list of tabs when shown",
        )

        self.add_argument(
            "no_current_recent_item",
            action="store_false",
            info="Don't show the current value in recent item lists like when right clicking the input",
        )

        self.add_argument(
            "tooltip_delay",
            type=int,
            info="The delay in ms for showing the tooltips",
        )

        self.add_argument(
            "notify_duration",
            type=int,
            info="How long notifications last",
        )

        self.add_argument(
            "minimal_info",
            action="store_true",
            info="Don't show the full info on conversation items",
        )

        self.add_argument(
            "font_family_serif",
            type=str,
            info="Font to use for serif",
        )

        self.add_argument(
            "font_family_sans",
            type=str,
            info="Font to use for sans",
        )

        self.add_argument(
            "font_family_mono",
            type=str,
            info="Font to use for monospace",
        )

        self.add_argument(
            "melt_site",
            type=str,
            info="The Melt site to use for uploads",
        )

        self.add_argument(
            "say_user_message",
            type=str,
            info="Default message to use when saying something as the user",
        )

        self.add_argument(
            "no_start_tasks",
            action="store_false",
            info="Don't start tasks automatically",
        )

        self.add_argument(
            "no_task_debounce",
            action="store_false",
            info="Don't debounce tasks when streaming",
        )

        self.add_argument(
            "task_debounce_delay",
            type=int,
            info="The delay of the task debouncer",
        )

        self.add_argument(
            "no_rich_console",
            action="store_false",
            info="Don't use the rich console",
        )

        self.add_argument(
            "debug",
            action="store_true",
            info="Print extra information",
        )

        self.add_argument(
            "debug_litellm",
            action="store_true",
            info="Print litellm information",
        )

        self.add_argument(
            "locket",
            type=str,
            action="append",
            info='Add a command to use as a locket. Format is "[name] [command]"',
        )

        self.add_argument(
            "no_log_references",
            action="store_false",
            info="Don't add model reference numbers to AI responses in the logs",
        )

        self.add_argument(
            "case_insensitive_highlights",
            action="store_true",
            info="Consider all cases when doing word highlights",
        )

        self.add_argument(
            "bound_highlights",
            action="store_true",
            info="Make highlights work with boundaries",
        )

        self.add_argument(
            "input_placeholder",
            type=str,
            info="Ask something to the AI",
        )

        self.add_argument(
            "no_tooltip_count",
            action="store_false",
            info="Don't show the number of items on the tab tooltips",
        )

        self.add_argument(
            "no_show_thinking",
            action="store_false",
            info="Don't show the thinking text when streaming",
        )

        self.add_argument(
            "no_strip_thoughts",
            action="store_false",
            info="Include the thoughts as part of the conversation history",
        )

        self.add_argument(
            "no_strip_thoughts_logs",
            action="store_false",
            info="Include the thoughts as part of the logs",
        )

        self.add_argument(
            "no_strip_thoughts_copy",
            action="store_false",
            info="Include the thoughts when copying AI",
        )

        self.add_argument(
            "strip_thoughts_views",
            action="store_true",
            info="Don't include the thoughts as part of the views",
        )

        self.add_argument(
            "no_snippet_button_explain",
            action="store_false",
            info="Don't show the Explain button in the snippets",
        )

        self.add_argument(
            "no_snippet_button_shell",
            action="store_false",
            info="Don't show the Shell button in the snippets",
        )

        self.add_argument(
            "no_snippet_button_python",
            action="store_false",
            info="Don't show the Python button in the snippets",
        )

        self.add_argument(
            "no_clear_files_on_submit",
            action="store_false",
            info="Don't clear the files when submitting a prompt",
        )

        self.add_argument(
            "no_confirm_run_shell",
            action="store_false",
            info="Run a shell command without confirmation",
        )

        self.add_argument(
            "no_confirm_run_python",
            action="store_false",
            info="Run a python command without confirmation",
        )

        self.add_argument(
            "no_confirm_explain",
            action="store_false",
            info="Run an explain command without confirmation",
        )

        self.add_argument(
            "snippets_max_lines",
            type=int,
            info="Max number of lines a snippet has before overflow",
        )

        self.add_argument(
            "snippets_max_lines_thoughts",
            type=int,
            info="Max number of lines a snippet has before overflow when they are thoughts",
        )

        self.add_argument(
            "snippets_max_lines_prompt",
            type=int,
            info="Max number of lines a snippet has before overflow when they are prompts",
        )

        self.add_argument(
            "snippets_wheel_vertical",
            action="store_true",
            info="Enable vertical scrollwheel on snippets",
        )

        self.add_argument(
            "snippets_wheel_horizontal",
            action="store_true",
            info="Enable horizontal scrollwheel on snippets",
        )

        self.add_argument(
            "no_recent_file_add",
            action="store_false",
            info="Don't add to the file field when using Recent, replace it entirely instead",
        )

        self.add_argument(
            "no_drop_file_add",
            action="store_false",
            info="Don't add to the file field when dropping a file, replace it entirely instead",
        )

        self.add_argument(
            "no_drag_and_drop",
            action="store_false",
            info="Disable drag and drop and the need for tkinterdnd2",
        )

        self.add_argument(
            "locket_prompt",
            type=str,
            info="The instruction prompt for the lockets",
        )

        self.add_argument(
            "no_browse_file_add",
            action="store_false",
            info="Replace the file field when picking a file instead of adding it",
        )

        self.add_argument(
            "load_tab_debouncer",
            type=int,
            info="The delay for the debouncer to load the tabs",
        )

        self.add_argument(
            "no_clear_intro",
            action="store_false",
            info="Don't clear the intro on the first prompt",
        )

        self.add_argument(
            "max_output_width",
            type=int,
            info="Limit the width of the output",
        )

        self.add_argument(
            "submit_on_write",
            action="store_true",
            info="Submit the prompt when Ok is pressed on the Write dialog",
        )

        self.add_argument(
            "no_spellcheck_input",
            action="store_false",
            info="Don't use spellchecking on the input",
        )

        self.add_argument(
            "no_spellcheck_write",
            action="store_false",
            info="Don't use spellchecking on the Write dialog",
        )

        self.add_argument(
            "no_spellcheck_other",
            action="store_false",
            info="Don't use spellchecking on other dialogs",
        )

        self.add_argument(
            "full_input_context",
            action="store_true",
            info="Show items in the input context",
        )

        self.add_argument(
            "max_tool_iterations",
            type=int,
            info="Max number of tool use iterations before it gets stopped",
        )

        self.add_argument(
            "model_in_input",
            action="store_true",
            info="Include the model name in the input's placeholder",
        )

        self.add_argument(
            "auto_close_tabs",
            action="store_true",
            info="Auto close tabs when the tab limit is reached",
        )

        self.add_argument(
            "theme_effect_color",
            type=str,
            info="Override the theme for the color used in text highlights",
        )

        self.add_argument(
            "theme_user_color",
            type=str,
            info="Override the theme for the color used for the user",
        )

        self.add_argument(
            "theme_ai_color",
            type=str,
            info="Override the theme for the color used for the ai",
        )

        self.add_argument(
            "theme_background",
            type=str,
            info="Override the theme for the color used for the output background",
        )

        self.add_argument(
            "theme_foreground",
            type=str,
            info="Override the theme for the color used for the output foreground",
        )

        self.add_argument(
            "confirm_files_prompt",
            action="store_true",
            info="Need to confirm when submitting a prompt with files",
        )

        self.add_argument(
            "max_prompt_length",
            type=int,
            info="Need to confirm when submitting a prompt longer than this",
        )

        self.add_argument(
            "stream_timeout",
            type=int,
            info="How long to wait for streams to respond before closing them",
        )

        self.add_argument(
            "tools_timeout",
            type=int,
            info="How long to wait for tools to respond before closing them",
        )

        self.add_argument(
            "highlight_threshold",
            type=int,
            info="How much pixels to drag before highlighting starts",
        )

        self.add_argument(
            "highlight_protection",
            type=int,
            info="How many seconds to block highlight after menus or dialogs close",
        )

        self.add_argument(
            "drag_scroll_speed",
            type=int,
            info="Max pixels to scroll per step when dragging a selection past the edge",
        )

        self.add_argument(
            "no_auto_last_model",
            action="store_false",
            info="Disable changing to the last model used in the tab automatically",
        )

        self.add_argument(
            "bottom_magnet",
            action="store_true",
            info="Auto drop when close to the bottom",
        )

        self.add_argument(
            "bottom_magnet_lines",
            type=int,
            info="How many lines is the threshold for the bottom magnet",
        )

        self.add_argument(
            "no_submit_just_files",
            action="store_false",
            info="Don't submit when there is no text in the input but there are files",
        )

        self.add_argument(
            "model_fallbacks",
            action="store_true",
            info="Enable model fallbacks using all configured models via litellm",
        )

        self.add_argument(
            "model_as_name",
            action="store_true",
            info="Use the model name as the name for the AI",
        )

        self.add_argument(
            "back_delay",
            type=int,
            info="How long to wait for consecutive back actions before resetting the back index (ms)",
        )

        self.add_argument(
            "no_link_documents",
            action="store_false",
            info="Don't print the document path when the documents are created",
        )

        self.add_argument(
            "no_link_images",
            action="store_false",
            info="Don't print the image path when images are created",
        )

        self.add_argument(
            "no_clear_model_picker",
            action="store_false",
            info="Don't clear the picked models after sending a prompt",
        )

        self.add_argument(
            "no_thought_snippets",
            action="store_false",
            info="Don't enclose the thoughts in snippets",
        )

        self.add_argument(
            "no_prompt_snippets",
            action="store_false",
            info="Don't enclose user prompts in a snippet",
        )

        self.add_argument(
            "prompt_snippets_lines",
            type=int,
            info="Minimum number of lines to wrap prompt in a snippet",
        )

        self.add_argument(
            "prompt_snippets_chars",
            type=int,
            info="Minimum number of characters to wrap prompt in a snippet",
        )

        self.add_argument(
            "tables_wheel_horizontal",
            action="store_true",
            info="Allow horizontal wheel on tables",
        )

        self.add_argument(
            "tables_wheel_vertical",
            action="store_true",
            info="Allow vertical wheel on tables",
        )

        self.add_argument(
            "terminal",
            type=str,
            info="Which terminal to prefer when running commands",
        )

        self.add_argument(
            "tables_max_lines",
            type=int,
            info="Max number of lines the tables have",
        )

        self.add_argument(
            "no_snippet_headers",
            action="store_false",
            info="Don't show the top header on snippets",
        )

        self.add_argument(
            "no_table_headers",
            action="store_false",
            info="Don't show the top header on tables",
        )

        self.add_argument(
            "no_submit_on_enter",
            action="store_false",
            info="Don't submit on Enter, use Ctrl+Enter instead",
        )

        self.add_argument(
            "no_write_prompt_on_newline",
            action="store_false",
            info="Don't show the Write dialog when doing newlines in the input",
        )

        self.add_argument(
            "write_prompt_sync",
            action="store_true",
            info="Update input box with the write dialog content on close",
        )

        self.add_argument(
            "new_tab_model",
            type=str,
            info="Force this model when making a new tab",
        )

        self.add_argument(
            "auto_autoscroll",
            action="store_true",
            info="Start autoscrolling automatically on responses",
        )

        self.add_argument(
            "auto_autoscroll_delay",
            type=int,
            info="Start auto autoscroll after these ms",
        )

        self.add_argument(
            "search_limit_1",
            type=int,
            info="Remove the web search tool after this many iterations",
        )

        self.add_argument(
            "search_limit_2",
            type=int,
            info="Remove the all search tools after this many iterations",
        )

        self.add_argument(
            "output_padding",
            type=int,
            info="The padding above and below the output",
        )

        self.add_argument(
            "scrollbar_hover_area",
            type=int,
            info="Valid wheel scroll area for the snippets and tables",
        )

        self.add_argument(
            "fixer_model",
            type=str,
            info="The model responsible for spelling and grammar fixes",
        )

        self.add_argument(
            "no_show_uselinks",
            action="store_false",
            info="Don't show the uselinks in the intro",
        )

        self.add_argument(
            "no_keep_uselinks",
            action="store_false",
            info="Don't keep the uselinks after the intro is removed",
        )

        self.add_argument(
            "max_tab_name",
            type=int,
            info="The maximum length of a tab name",
        )

        self.add_argument(
            "spellcheck_min_length",
            type=int,
            info="The minimum length of a word for spellcheck",
        )

        self.add_argument(
            "deselect_on_input_click",
            action="store_true",
            info="Deselect the output when clicking on the input",
        )

        self.add_argument(
            "stream_retries",
            type=int,
            info="The number of retries for streaming",
        )

        self.add_argument(
            "scroller_amount",
            type=int,
            info="The amount of pixels to scroll when using the scroller buttons",
        )

        self.add_argument(
            "list_sort",
            type=str,
            choices=["asc", "desc"],
            info="Control the sort order of files in list commands (asc or desc)",
        )

        self.add_argument(
            "tables_wheel_vertical_amount",
            type=int,
            info="The amount of pixels to scroll when using the vertical wheel on tables",
        )

        self.add_argument(
            "tables_wheel_horizontal_amount",
            type=int,
            info="The amount of pixels to scroll when using the horizontal wheel on tables",
        )

        self.add_argument(
            "snippets_wheel_vertical_amount",
            type=int,
            info="The amount of pixels to scroll when using the vertical wheel on snippets",
        )

        self.add_argument(
            "snippets_wheel_horizontal_amount",
            type=int,
            info="The amount of pixels to scroll when using the horizontal wheel on snippets",
        )

        self.add_argument(
            "open_log",
            action="store_true",
            info="Open the log file after creation",
        )

        self.add_argument(
            "hard_autoscroll",
            action="store_true",
            info="Make autoscroll persistent by default",
        )

        self.add_argument(
            "no_show_files",
            action="store_false",
            info="Don't show the used files in the prompts",
        )

        self.add_argument(
            "no_format_streaming",
            action="store_false",
            info="Don't format the streaming output",
        )

        self.add_argument(
            "no_auto_portrait",
            action="store_false",
            info="Disable automatic portrait mode",
        )

        self.add_argument(
            "auto_portrait_delay",
            type=int,
            info="The delay for automatic portrait mode",
        )

        self.add_argument(
            "section_start",
            type=str,
            info="The start tag to define fragment and character item names",
        )

        self.add_argument(
            "section_end",
            type=str,
            info="The end tag to define fragment and character item names",
        )

        self.add_argument(
            "fragment_start",
            type=str,
            info="The start tag when using fragments in System, Characters, or the input",
        )

        self.add_argument(
            "fragment_end",
            type=str,
            info="The end tag when using fragments in System, Characters, or the input",
        )

        self.add_argument(
            "no_expand_fragments_prompt",
            action="store_false",
            info="Do not expand prompt fragments in the displayed prompt",
        )

        self.add_argument(
            "expand_fragments_recent",
            action="store_true",
            info="Expand prompt fragments in recent prompt items",
        )
