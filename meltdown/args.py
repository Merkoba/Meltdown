from __future__ import annotations

# Standard
import sys
import shlex
import appdirs  # type: ignore
import urllib.request
from pathlib import Path
from typing import Any

# Modules
from .app import app
from .shared import shared


class Args:
    # When adding new arguments here
    # the corresponding items should be added to argspec.py
    def __init__(self) -> None:
        same_lang = (
            "Use the same language as the provided text, not necessarily english."
        )

        locket_prompt_text = (
            "You are answering on behalf of a user who has sensitive data visible"
            " only to you. Do not print, list, or summarize the raw data. Answer"
            " the user's specific question using the data, but treat the raw values"
            " as invisible to anyone reading the screen. Be direct and helpful,"
            f" but never produce a dump. {same_lang}"
        )

        summarize_prompt_text = (
            "Summarize this, without addressing me."
            f" Take into account the whole text, not just the last part. {same_lang}"
        )

        app.arguments.obj = self
        self.locket_prompt = locket_prompt_text
        self.force = False
        self.tooltips = True
        self.scrollbars = True
        self.colors = True
        self.avatars = True
        self.names = True
        self.keyboard = True
        self.taps = True
        self.taps_command = ""
        self.wrap_tabs = False
        self.wrap_menus = True
        self.maximize = False
        self.show_tabs = True
        self.allow_empty = True
        self.bottom = True
        self.bottom_autohide = True
        self.reorder = True
        self.tab_numbers = False
        self.test = ""
        self.alt_palette = False
        self.width = 0
        self.height = 0
        self.max_tabs = 100
        self.config = ""
        self.session = ""
        self.on_log = ""
        self.on_log_text = ""
        self.on_log_json = ""
        self.on_log_markdown = ""
        self.log_signal = ""
        self.log_signal_text = ""
        self.log_signal_json = ""
        self.log_signal_markdown = ""
        self.open_log = False
        self.on_copy = ""
        self.f1 = ""
        self.f2 = ""
        self.f3 = ""
        self.f4 = ""
        self.f5 = ""
        self.f6 = ""
        self.f7 = ""
        self.f8 = ""
        self.f9 = ""
        self.f10 = ""
        self.f11 = ""
        self.f12 = ""
        self.shift_f1 = ""
        self.shift_f2 = ""
        self.shift_f3 = ""
        self.shift_f4 = ""
        self.shift_f5 = ""
        self.shift_f6 = ""
        self.shift_f7 = ""
        self.shift_f8 = ""
        self.shift_f9 = ""
        self.shift_f10 = ""
        self.shift_f11 = ""
        self.shift_f12 = ""
        self.input = ""
        self.aliases: list[str] = []
        self.top_buttons: list[str] = []
        self.triggers: list[str] = []
        self.tasks: list[str] = []
        self.max_tab_width = 0
        self.old_tabs_minutes = 60
        self.max_list_items = 50
        self.list_item_width = 100
        self.drag_threshold = 90
        self.tab_highlight = True
        self.quiet = False
        self.delay = 0.1
        self.format_streaming = True
        self.format_pause = 2.0
        self.command_prefix = "/"
        self.andchar = "&"
        self.commands = True
        self.compact = False
        self.compact_top = False
        self.compact_details_1 = False
        self.compact_details_2 = False
        self.compact_input = False
        self.show_intro = True
        self.show_header = True
        self.autorun = ""
        self.console = False
        self.console_height = 3
        self.console_vi = False
        self.input_memory = True
        self.input_memory_min = 5
        self.input_memory_max = 30
        self.input_memory_max_items = 1000
        self.listen = False
        self.listen_file = ""
        self.sticky = False
        self.commandoc = ""
        self.argumentdoc = ""
        self.keyboardoc = ""
        self.scriptdoc = ""
        self.after_stream = ""
        self.clean_slate = True
        self.tabs_always = False
        self.model_feedback = True
        self.time = True
        self.verbose = False
        self.emojis = True
        self.write_button = True
        self.log_feedback = True
        self.avatars_logs = True
        self.avatars_uploads = True
        self.files_logs = True
        self.files_uploads = True
        self.generic_names_logs = False
        self.generic_names_uploads = False
        self.browser = ""
        self.file_manager = ""
        self.wrap_textbox = True
        self.font_diff = 0
        self.menu_font_diff = 0
        self.dialog_title_font_diff = 0
        self.tabs_wheel = True
        self.display_wheel = True
        self.ordered_char = "."
        self.unordered_char = "•"
        self.ordered_spacing = "auto"
        self.unordered_spacing = "auto"
        self.start_tasks = True
        self.markdown = "both"
        self.markdown_snippets = "ai"
        self.markdown_ordered = "ai"
        self.markdown_unordered = "ai"
        self.markdown_italic_asterisk = "ai"
        self.markdown_italic_underscore = "ai"
        self.markdown_bold_asterisk = "ai"
        self.markdown_bold_underscore = "ai"
        self.markdown_tablink = "ai"
        self.markdown_promptlink = "ai"
        self.markdown_filelink = "ai"
        self.markdown_commandlink = "ai"
        self.markdown_scriptlink = "ai"
        self.markdown_highlight = "ai"
        self.markdown_quote = "both"
        self.markdown_email = "both"
        self.markdown_url = "both"
        self.markdown_link = "ai"
        self.markdown_path = "both"
        self.markdown_header = "ai"
        self.markdown_separator = "ai"
        self.markdown_table = "ai"
        self.markdown_join = "none"
        self.markdown_clean = "none"
        self.markdown_think = "ai"
        self.markdown_roles = "ai"
        self.tablink_effects = "color"
        self.filelink_effects = "color"
        self.commandlink_effects = "color"
        self.bold_effects = "bold"
        self.italic_effects = "italic_color"
        self.highlight_effects = "color"
        self.highlight_2_effects = "background"
        self.promptlink_effects = "color"
        self.quote_effects = "color"
        self.list_effects = "color"
        self.email_effects = "color"
        self.url_effects = "underline"
        self.link_effects = "underline"
        self.path_effects = "underline"
        self.header_1_effects = "bold"
        self.header_2_effects = "bold"
        self.header_3_effects = "bold"
        self.header_4_effects = "bold"
        self.header_5_effects = "bold"
        self.header_6_effects = "bold"
        self.table_effects = "monospace"
        self.scriptlink_effects = "color"
        self.errors = False
        self.log_errors = True
        self.program_text = ""
        self.program_json = ""
        self.program_markdown = ""
        self.program = ""
        self.gestures = True
        self.gestures_threshold = 20
        self.gestures_left = ""
        self.gestures_right = ""
        self.gestures_up = ""
        self.gestures_down = ""
        self.increment_logs = True
        self.confirm_close = True
        self.confirm_clear = True
        self.confirm_delete = True
        self.confirm_exit = True
        self.fill_prompt = True
        self.scroll_pixels = 80
        self.scrollbar_hover_area = 50
        self.smooth_scroll = True
        self.smooth_autoscroll = True
        self.smart_scroll = False
        self.smart_scroll_lines = 2
        self.auto_bottom = True
        self.use_keywords = True
        self.snippets_font = "monospace"
        self.short_labels = False
        self.show_labels = True
        self.short_buttons = False
        self.syntax_highlighting = True
        self.emoji_storage = "💾"
        self.name_mode = "random"
        self.auto_name = True
        self.auto_name_length = 30
        self.tab_double_click = True
        self.arrow_mode = "history"
        self.display_mode = False
        self.no_exit = False
        self.disable_buttons = True
        self.scroll_percentage = False
        self.scroll_percentage_reverse = False
        self.item_numbers = False
        self.name_menu = True
        self.word_menu = True
        self.email_menu = True
        self.url_menu = True
        self.link_menu = True
        self.path_menu = True
        self.list_menu = True
        self.files: list[str] = []
        self.durations = False
        self.separators = False
        self.help_prompt = app.lang("arg_help_prompt")
        self.explain_prompt = app.lang("arg_explain_prompt")
        self.elaborate_prompt = app.lang("arg_elaborate_prompt")
        self.new_prompt = app.lang("arg_new_prompt")
        self.summarize_prompt = summarize_prompt_text
        self.summarize_model = ""
        self.custom_prompts: list[str] = []
        self.on_shift_middle_click = ""
        self.on_ctrl_middle_click = ""
        self.on_ctrl_shift_middle_click = ""
        self.temporary = False
        self.clean = False
        self.profile = "main"
        self.limit_tokens = True
        self.clean_names = True
        self.border_color = ""
        self.border_size = 5
        self.title = ""
        self.icon = ""
        self.autoscroll_delay = 2000
        self.autoscroll_interrupt = True
        self.show_autoscroll = True
        self.scroller_buttons = True
        self.portrait = ""
        self.command_history = True
        self.shorten_paths = True
        self.separate_logs = True
        self.separate_uploads = True
        self.ascii_logs = False
        self.quote_used_words = True
        self.open_on_log = False
        self.list_item_max_length = 5 * 1000
        self.response_file = ""
        self.response_program = ""
        self.use_program = ""
        self.use_both = False
        self.theme = ""
        self.tab_tooltip_length = 235
        self.uselinks: list[str] = []
        self.concat_logs = False
        self.mouse_scroll = False
        self.thinking_text = app.lang("arg_thinking_text")
        self.generating_text = app.lang("arg_generating_text")
        self.media_dir = ""
        self.logs_dir = ""
        self.images_dir = ""
        self.documents_dir = ""
        self.scripts_dir = ""
        self.stash_dir = ""
        self.log_name_user = ""
        self.log_name_ai = ""
        self.upload_name_user = ""
        self.upload_name_ai = ""
        self.upload_title = ""
        self.upload_format = ""
        self.upload_prompts = True
        self.upload_thoughts = False
        self.pdf_prompts = True
        self.pdf_thoughts = False
        self.pdf_open = True
        self.pdf_details = True
        self.pdf_feedback = True
        self.signals = ""
        self.config_dir = ""
        self.data_dir = ""
        self.border_effect = False
        self.border_effect_color = ""
        self.argfile = ""
        self.max_items = 500
        self.variables: list[str] = []
        self.fourget_instances: list[str] = []
        self.variable_prefix = "$"
        self.keep_empty_tab = True
        self.join_lines_char = "👾"
        self.delimiter = ":"
        self.pin_icon = "⭐"
        self.auto_sort_pins = False
        self.image_size = "1024x1024"
        self.image_quality = "auto"
        self.image_model = "gpt-image-2"
        self.auto_title = False
        self.title_model = ""
        self.auto_program = False
        self.crop_user = 0
        self.explain_sample = 250
        self.markdown_think_start = app.lang("arg_markdown_think_start")
        self.markdown_think_end = app.lang("arg_markdown_think_end")
        self.role_user_text = app.lang("arg_role_user_text")
        self.role_assistant_text = app.lang("arg_role_assistant_text")
        self.role_system_text = ""
        self.reverse_tablist = False
        self.extra_info_logs = False
        self.extra_info_uploads = False
        self.current_recent_item = True
        self.tooltip_delay = 600
        self.notify_duration = 5000
        self.minimal_info = False
        self.font_family_serif = "serif"
        self.font_family_sans = "sans-serif"
        self.font_family_mono = "monospace"
        self.melt_site = "https://melt.merkoba.com"
        self.say_user_message = "Say this"
        self.task_debounce = True
        self.task_debounce_delay = 5
        self.rich_console = True
        self.debug = False
        self.debug_litellm = False
        self.like_prompt = app.lang("arg_like_prompt")
        self.dislike_prompt = app.lang("arg_dislike_prompt")
        self.lockets: list[str] = []
        self.log_references = True
        self.case_insensitive_highlights = False
        self.bound_highlights = False
        self.input_placeholder = app.lang("arg_input_placeholder")
        self.tooltip_count = True
        self.auto_scroll = True
        self.auto_scroll_anchor = True
        self.auto_scroll_response = False
        self.show_thinking = True
        self.strip_thoughts = True
        self.strip_thoughts_logs = True
        self.strip_thoughts_copy = True
        self.strip_thoughts_views = False
        self.snippet_button_explain = True
        self.snippet_button_shell = True
        self.snippet_button_python = True
        self.snippets_max_lines = 16
        self.snippets_max_lines_thoughts = 4
        self.snippets_max_lines_prompt = 4
        self.snippets_wheel_vertical = False
        self.snippets_wheel_horizontal = False
        self.clear_files_on_submit = True
        self.confirm_run_shell = True
        self.confirm_run_python = True
        self.confirm_explain = True
        self.browse_file_add = True
        self.recent_file_add = True
        self.drop_file_add = True
        self.drag_and_drop = True
        self.promptlink = "%@"
        self.tablink = "%|"
        self.filelink = "$$"
        self.commandlink = "$^"
        self.scriptlink = "@$"
        self.load_tab_debouncer = 250
        self.clear_intro = True
        self.max_output_width = 0
        self.submit_on_write = False
        self.spellcheck_input = True
        self.spellcheck_write = True
        self.spellcheck_other = True
        self.full_input_context = False
        self.max_tool_iterations = 20
        self.model_in_input = False
        self.auto_close_tabs = False
        self.theme_effect_color = ""
        self.theme_user_color = ""
        self.theme_ai_color = ""
        self.theme_background = ""
        self.theme_foreground = ""
        self.confirm_files_prompt = False
        self.max_prompt_length = 2000
        self.stream_timeout = 300
        self.tools_timeout = 120
        self.highlight_threshold = 3
        self.highlight_protection = 1
        self.drag_scroll_speed = 12
        self.auto_last_model = True
        self.bottom_magnet = False
        self.bottom_magnet_lines = 2
        self.submit_just_files = True
        self.model_fallbacks = False
        self.model_as_name = False
        self.back_delay = 5000
        self.link_documents = True
        self.link_images = True
        self.llama_server = ""
        self.clear_model_picker = True
        self.thought_snippets = True
        self.tables_wheel_vertical = False
        self.tables_wheel_horizontal = False
        self.tables_max_lines = 11
        self.terminal = ""
        self.snippet_headers = True
        self.table_headers = True
        self.prompt_snippets = True
        self.prompt_snippets_lines = 5
        self.prompt_snippets_chars = 1000
        self.submit_on_enter = True
        self.write_prompt_on_newline = True
        self.write_prompt_sync = False
        self.new_tab_model = ""
        self.auto_autoscroll = False
        self.auto_autoscroll_delay = 3000
        self.search_limit_1 = 1
        self.search_limit_2 = 2
        self.output_padding = 10
        self.max_text_insert = 0
        self.fixer_model = ""
        self.language = "english"
        self.show_uselinks = True
        self.keep_uselinks = True
        self.max_tab_name = 70
        self.spellcheck_min_length = 5
        self.deselect_on_input_click = False
        self.stream_retries = 3
        self.scroller_amount = 30
        self.dim = True
        self.tab_scroll_change = False
        self.tab_wheel_change = False
        self.list_sort = "desc"
        self.tables_wheel_vertical_amount = 1
        self.tables_wheel_horizontal_amount = 1
        self.snippets_wheel_vertical_amount = 1
        self.snippets_wheel_horizontal_amount = 1
        self.hard_autoscroll = False
        self.show_files = True
        self.auto_portrait = True
        self.auto_portrait_delay = 3000
        self.section_start = "[["
        self.section_end = "]]"
        self.fragment_start = "{{"
        self.fragment_end = "}}"
        self.expand_fragments_prompt = True
        self.expand_fragments_recent = False

    def parse(self) -> None:
        self.fill_functions()
        self.fill_gestures()

        for attr_name, attr_value in vars(self).items():
            app.argspec.defaults[attr_name] = attr_value

        self.load_argfile()

        # Add here accumulative or negation
        other_name = [
            ("alias", "aliases"),
            ("file", "files"),
            ("top_button", "top_buttons"),
            ("trigger", "triggers"),
            ("task", "tasks"),
            ("custom_prompt", "custom_prompts"),
            ("uselink", "uselinks"),
            ("var", "variables"),
            ("locket", "lockets"),
            ("fourget_instance", "fourget_instances"),
            ("no_tooltips", "tooltips"),
            ("no_scrollbars", "scrollbars"),
            ("no_colors", "colors"),
            ("no_avatars", "avatars"),
            ("no_names", "names"),
            ("no_keyboard", "keyboard"),
            ("no_tabs", "show_tabs"),
            ("no_taps", "taps"),
            ("no_empty", "allow_empty"),
            ("no_bottom_autohide", "bottom_autohide"),
            ("no_bottom", "bottom"),
            ("no_reorder", "reorder"),
            ("no_tab_highlight", "tab_highlight"),
            ("no_commands", "commands"),
            ("no_intro", "show_intro"),
            ("no_header", "show_header"),
            ("no_clean_slate", "clean_slate"),
            ("no_emojis", "emojis"),
            ("no_model_feedback", "model_feedback"),
            ("no_input_memory", "input_memory"),
            ("no_write_button", "write_button"),
            ("no_log_feedback", "log_feedback"),
            ("no_wrap_textbox", "wrap_textbox"),
            ("no_log_errors", "log_errors"),
            ("no_time", "time"),
            ("no_gestures", "gestures"),
            ("no_increment_logs", "increment_logs"),
            ("no_confirm_close", "confirm_close"),
            ("no_confirm_clear", "confirm_clear"),
            ("no_confirm_delete", "confirm_delete"),
            ("no_fill_prompt", "fill_prompt"),
            ("no_smooth_scroll", "smooth_scroll"),
            ("no_smooth_autoscroll", "smooth_autoscroll"),
            ("no_keywords", "use_keywords"),
            ("no_labels", "show_labels"),
            ("no_syntax_highlighting", "syntax_highlighting"),
            ("no_auto_name", "auto_name"),
            ("no_tab_double_click", "tab_double_click"),
            ("no_disable_buttons", "disable_buttons"),
            ("no_auto_bottom", "auto_bottom"),
            ("no_name_menu", "name_menu"),
            ("no_word_menu", "word_menu"),
            ("no_email_menu", "email_menu"),
            ("no_url_menu", "url_menu"),
            ("no_link_menu", "link_menu"),
            ("no_path_menu", "path_menu"),
            ("no_list_menu", "list_menu"),
            ("no_files_logs", "files_logs"),
            ("no_files_uploads", "files_uploads"),
            ("no_tabs_wheel", "tabs_wheel"),
            ("no_display_wheel", "display_wheel"),
            ("no_limit_tokens", "limit_tokens"),
            ("no_clean_names", "clean_names"),
            ("no_autoscroll", "show_autoscroll"),
            ("no_scroller_buttons", "scroller_buttons"),
            ("no_command_history", "command_history"),
            ("no_shorten_paths", "shorten_paths"),
            ("no_separate_logs", "separate_logs"),
            ("no_separate_uploads", "separate_uploads"),
            ("no_quote_used_words", "quote_used_words"),
            ("no_keep_empty_tab", "keep_empty_tab"),
            ("no_autoscroll_interrupt", "autoscroll_interrupt"),
            ("no_wrap_menus", "wrap_menus"),
            ("no_avatars_logs", "avatars_logs"),
            ("no_avatars_uploads", "avatars_uploads"),
            ("no_current_recent_item", "current_recent_item"),
            ("no_start_tasks", "start_tasks"),
            ("no_task_debounce", "task_debounce"),
            ("no_rich_console", "rich_console"),
            ("no_log_references", "log_references"),
            ("no_tooltip_count", "tooltip_count"),
            ("no_auto_scroll", "auto_scroll"),
            ("no_auto_scroll_anchor", "auto_scroll_anchor"),
            ("no_show_thinking", "show_thinking"),
            ("no_strip_thoughts", "strip_thoughts"),
            ("no_strip_thoughts_logs", "strip_thoughts_logs"),
            ("no_strip_thoughts_copy", "strip_thoughts_copy"),
            ("no_snippet_button_explain", "snippet_button_explain"),
            ("no_snippet_button_shell", "snippet_button_shell"),
            ("no_snippet_button_python", "snippet_button_python"),
            ("no_confirm_run_shell", "confirm_run_shell"),
            ("no_confirm_run_python", "confirm_run_python"),
            ("no_confirm_explain", "confirm_explain"),
            ("no_recent_file_add", "recent_file_add"),
            ("no_drop_file_add", "drop_file_add"),
            ("no_drag_and_drop", "drag_and_drop"),
            ("no_browse_file_add", "browse_file_add"),
            ("no_clear_files_on_submit", "clear_files_on_submit"),
            ("no_clear_intro", "clear_intro"),
            ("no_spellcheck_input", "spellcheck_input"),
            ("no_spellcheck_write", "spellcheck_write"),
            ("no_spellcheck_other", "spellcheck_other"),
            ("no_upload_prompts", "upload_prompts"),
            ("no_auto_last_model", "auto_last_model"),
            ("no_submit_just_files", "submit_just_files"),
            ("no_link_documents", "link_documents"),
            ("no_link_images", "link_images"),
            ("no_clear_model_picker", "clear_model_picker"),
            ("no_thought_snippets", "thought_snippets"),
            ("no_snippet_headers", "snippet_headers"),
            ("no_table_headers", "table_headers"),
            ("no_prompt_snippets", "prompt_snippets"),
            ("no_submit_on_enter", "submit_on_enter"),
            ("no_write_prompt_on_newline", "write_prompt_on_newline"),
            ("no_show_uselinks", "show_uselinks"),
            ("no_keep_uselinks", "keep_uselinks"),
            ("no_dim", "dim"),
            ("no_pdf_prompts", "pdf_prompts"),
            ("no_pdf_open", "pdf_open"),
            ("no_pdf_details", "pdf_details"),
            ("no_pdf_feedback", "pdf_feedback"),
            ("no_show_files", "show_files"),
            ("no_format_streaming", "format_streaming"),
            ("no_auto_portrait", "auto_portrait"),
            ("no_confirm_exit", "confirm_exit"),
            ("no_expand_fragments_prompt", "expand_fragments_prompt"),
        ]

        for r_item in other_name:
            app.arguments.get_value(*r_item)

        # Add values or enablers
        normals = [
            "format_pause",
            "debug",
            "pdf_thoughts",
            "debug_litellm",
            "maximize",
            "width",
            "height",
            "test",
            "config",
            "session",
            "tab_numbers",
            "max_tabs",
            "input",
            "force",
            "f1",
            "f2",
            "f3",
            "f4",
            "f5",
            "f6",
            "f7",
            "f8",
            "f9",
            "f10",
            "f11",
            "f12",
            "shift_f1",
            "shift_f2",
            "shift_f3",
            "shift_f4",
            "shift_f5",
            "shift_f6",
            "shift_f7",
            "shift_f8",
            "shift_f9",
            "shift_f10",
            "shift_f11",
            "shift_f12",
            "alt_palette",
            "max_tab_width",
            "old_tabs_minutes",
            "max_list_items",
            "list_item_width",
            "drag_threshold",
            "quiet",
            "delay",
            "command_prefix",
            "andchar",
            "compact_details_1",
            "compact_details_2",
            "compact_top",
            "compact_input",
            "autorun",
            "console_height",
            "console_vi",
            "verbose",
            "listen",
            "listen_file",
            "sticky",
            "commandoc",
            "argumentdoc",
            "keyboardoc",
            "scriptdoc",
            "after_stream",
            "tabs_always",
            "input_memory_min",
            "input_memory_max",
            "input_memory_max_items",
            "browser",
            "file_manager",
            "font_diff",
            "menu_font_diff",
            "dialog_title_font_diff",
            "on_log",
            "on_log_text",
            "on_log_json",
            "on_log_markdown",
            "open_log",
            "log_signal",
            "log_signal_text",
            "log_signal_json",
            "log_signal_markdown",
            "on_copy",
            "errors",
            "program_text",
            "program_json",
            "program_markdown",
            "program",
            "gestures_threshold",
            "gestures_left",
            "gestures_right",
            "gestures_up",
            "gestures_down",
            "scroll_pixels",
            "scrollbar_hover_area",
            "smart_scroll_lines",
            "snippets_font",
            "short_labels",
            "short_buttons",
            "emoji_storage",
            "name_mode",
            "auto_name_length",
            "arrow_mode",
            "display_mode",
            "compact",
            "no_exit",
            "summarize_prompt",
            "summarize_model",
            "scroll_percentage",
            "scroll_percentage_reverse",
            "item_numbers",
            "durations",
            "separators",
            "markdown",
            "markdown_snippets",
            "markdown_ordered",
            "markdown_unordered",
            "markdown_italic_asterisk",
            "markdown_italic_underscore",
            "markdown_bold_asterisk",
            "markdown_bold_underscore",
            "markdown_tablink",
            "markdown_promptlink",
            "markdown_filelink",
            "markdown_commandlink",
            "markdown_scriptlink",
            "markdown_highlight",
            "markdown_quote",
            "markdown_email",
            "markdown_url",
            "markdown_link",
            "markdown_path",
            "markdown_header",
            "markdown_separator",
            "markdown_table",
            "markdown_join",
            "markdown_clean",
            "markdown_think",
            "markdown_roles",
            "help_prompt",
            "explain_prompt",
            "elaborate_prompt",
            "new_prompt",
            "like_prompt",
            "dislike_prompt",
            "role_user_text",
            "role_assistant_text",
            "role_system_text",
            "on_shift_middle_click",
            "on_ctrl_middle_click",
            "on_ctrl_shift_middle_click",
            "temporary",
            "clean",
            "profile",
            "console",
            "border_color",
            "border_size",
            "title",
            "icon",
            "autoscroll_delay",
            "portrait",
            "open_on_log",
            "ordered_spacing",
            "unordered_spacing",
            "list_item_max_length",
            "response_file",
            "response_program",
            "use_program",
            "use_both",
            "taps_command",
            "theme",
            "tablink_effects",
            "filelink_effects",
            "commandlink_effects",
            "bold_effects",
            "italic_effects",
            "highlight_effects",
            "highlight_2_effects",
            "promptlink_effects",
            "quote_effects",
            "list_effects",
            "email_effects",
            "url_effects",
            "link_effects",
            "path_effects",
            "header_1_effects",
            "header_2_effects",
            "header_3_effects",
            "header_4_effects",
            "header_5_effects",
            "header_6_effects",
            "table_effects",
            "scriptlink_effects",
            "tab_tooltip_length",
            "ascii_logs",
            "concat_logs",
            "mouse_scroll",
            "thinking_text",
            "generating_text",
            "media_dir",
            "logs_dir",
            "images_dir",
            "documents_dir",
            "scripts_dir",
            "stash_dir",
            "log_name_user",
            "log_name_ai",
            "generic_names_logs",
            "generic_names_uploads",
            "signals",
            "config_dir",
            "data_dir",
            "border_effect",
            "border_effect_color",
            "argfile",
            "max_items",
            "variable_prefix",
            "join_lines_char",
            "delimiter",
            "wrap_tabs",
            "pin_icon",
            "auto_sort_pins",
            "image_size",
            "image_quality",
            "image_model",
            "auto_title",
            "title_model",
            "auto_program",
            "crop_user",
            "explain_sample",
            "markdown_think_start",
            "markdown_think_end",
            "reverse_tablist",
            "extra_info_logs",
            "extra_info_uploads",
            "tooltip_delay",
            "notify_duration",
            "minimal_info",
            "font_family_serif",
            "font_family_sans",
            "font_family_mono",
            "melt_site",
            "upload_name_user",
            "upload_name_ai",
            "upload_format",
            "upload_title",
            "say_user_message",
            "task_debounce_delay",
            "case_insensitive_highlights",
            "bound_highlights",
            "input_placeholder",
            "strip_thoughts_views",
            "snippets_max_lines",
            "snippets_max_lines_thoughts",
            "snippets_max_lines_prompt",
            "snippets_wheel_vertical",
            "snippets_wheel_horizontal",
            "uselink",
            "tablink",
            "promptlink",
            "filelink",
            "commandlink",
            "scriptlink",
            "locket_prompt",
            "load_tab_debouncer",
            "max_output_width",
            "submit_on_write",
            "full_input_context",
            "max_tool_iterations",
            "model_in_input",
            "auto_close_tabs",
            "theme_effect_color",
            "write_prompt_sync",
            "theme_user_color",
            "theme_ai_color",
            "theme_background",
            "theme_foreground",
            "confirm_files_prompt",
            "max_prompt_length",
            "stream_timeout",
            "tools_timeout",
            "highlight_threshold",
            "highlight_protection",
            "drag_scroll_speed",
            "smart_scroll",
            "bottom_magnet_lines",
            "prompt_snippets_lines",
            "prompt_snippets_chars",
            "upload_thoughts",
            "model_fallbacks",
            "model_as_name",
            "back_delay",
            "llama_server",
            "tables_wheel_horizontal",
            "tables_wheel_vertical",
            "tables_max_lines",
            "terminal",
            "bottom_magnet",
            "new_tab_model",
            "auto_autoscroll",
            "auto_autoscroll_delay",
            "search_limit_1",
            "search_limit_2",
            "output_padding",
            "max_text_insert",
            "fixer_model",
            "language",
            "max_tab_name",
            "spellcheck_min_length",
            "deselect_on_input_click",
            "stream_retries",
            "scroller_amount",
            "list_sort",
            "tables_wheel_vertical_amount",
            "tables_wheel_horizontal_amount",
            "snippets_wheel_vertical_amount",
            "snippets_wheel_horizontal_amount",
            "tab_scroll_change",
            "tab_wheel_change",
            "open_log",
            "hard_autoscroll",
            "auto_scroll_response",
            "auto_portrait_delay",
            "section_start",
            "section_end",
            "fragment_start",
            "fragment_end",
            "expand_fragments_recent",
        ]

        for n_item in normals:
            app.arguments.get_value(n_item)

        no_strip = [
            "ordered_char",
            "unordered_char",
        ]

        for ns_item in no_strip:
            app.arguments.get_value(ns_item, no_strip=True)

        # Stdin is missing when launched fully detached (no console at all)
        if (sys.stdin is not None) and (not sys.stdin.isatty()):
            self.input = sys.stdin.read()
        else:
            string_arg = app.arguments.string_arg()

            if string_arg:
                self.input = string_arg[:2000]

        if self.display_mode:
            self.compact = True
            self.compact_top = True
            self.compact_details_1 = True
            self.compact_details_2 = True
            self.compact_input = True
            self.show_tabs = False
            self.show_intro = False
            self.show_header = False

        self.fix_prefix()
        self.parser = app.arguments.parser

    def fix_prefix(self) -> None:
        """Rebuild the default key/gesture commands when a custom command prefix is used."""
        old = app.argspec.defaults.get("command_prefix", "")
        new = self.command_prefix

        if (not old) or (old == new):
            return

        names = [f"f{num}" for num in range(1, 13)]
        names.extend(f"shift_f{num}" for num in range(1, 13))
        names.extend(["gestures_left", "gestures_right", "gestures_up"])
        names.extend(["gestures_down", "taps_command"])

        # Those defaults were filled in before the arguments were read, so
        # they still carry the default prefix and would not run as commands.
        for name in names:
            value = getattr(self, name, "")

            if value and (value == app.argspec.defaults.get(name)):
                if value.startswith(old):
                    setattr(self, name, new + value[len(old) :])

    def fill_functions(self) -> None:
        def add(num: int, func: str, shift: bool = False) -> None:
            if shift:
                if not getattr(self, f"shift_f{num}"):
                    setattr(self, f"shift_f{num}", self.command_prefix + func)
            elif not getattr(self, f"f{num}"):
                setattr(self, f"f{num}", self.command_prefix + func)

        add(1, "help")
        add(2, "findprev")
        add(3, "findnext")
        add(4, "close")
        add(5, "reset")
        add(6, "delete")
        add(7, "clear")
        add(8, "compact")
        add(9, "autoscroll")
        add(10, "logtext")
        add(11, "fullscreen")
        add(12, "list")

        # With Shift
        add(1, "commands", True)
        add(3, "findprev", True)
        add(5, "upload", True)
        add(9, "autoscrollup", True)
        add(10, "logjson", True)
        add(12, "last", True)

    def fill_gestures(self) -> None:
        if not self.gestures_left:
            self.gestures_left = f"{self.command_prefix}left"

        if not self.gestures_right:
            self.gestures_right = f"{self.command_prefix}right"

        if not self.gestures_up:
            self.gestures_up = f"{self.command_prefix}top"

        if not self.gestures_down:
            self.gestures_down = f"{self.command_prefix}bottom"

        if not self.taps_command:
            self.taps_command = f"{self.command_prefix}palette"

    def show_help(
        self, tab_id: str | None = None, filter_text: str | None = None
    ) -> None:
        from .display import display

        text = self.get_argtext(filter_text)
        display.print(text, tab_id=tab_id)
        display.format_text(tab_id=tab_id, mode="all")

    def get_argtext(self, filter_text: str | None = None) -> str:
        from .utils import utils

        sep = "\n\n---\n\n"
        text = ""
        filter_lower = ""

        if not filter_text:
            text = "# Arguments\n\n"
            text += "Here are all the available command line arguments:\n\n"
        else:
            filter_lower = filter_text.lower()

        first_item = True

        for key in app.argspec.arguments:
            if key == "string_arg":
                continue

            arg = app.argspec.arguments[key]
            info = arg.get("help", "")

            if filter_text:
                if filter_lower not in key.lower():
                    if filter_lower not in info.lower():
                        continue

            if not first_item:
                text += sep
            else:
                first_item = False

            name = key.replace("_", "-")
            text += f"### {name}"

            if info:
                text += "\n\n"
                text += info

            defvalue = app.argspec.defaults.get(key)

            if defvalue is not None:
                if isinstance(defvalue, str):
                    if defvalue == "":
                        defvalue = "[Empty string]"
                    elif defvalue.strip() == "":
                        spaces = defvalue.count(" ")

                        ds = utils.singular_or_plural(
                            spaces, app.lang("space"), app.lang("spaces")
                        )

                        defvalue = f"[{spaces} {ds}]"
                    else:
                        defvalue = f'"{defvalue}"'

                text += "\n\n"
                text += f"Default: {defvalue}"

            choices = arg.get("choices", [])

            if choices:
                text += "\n\n"
                text += "Choices: "

                choicestr = [
                    f'"{choice}"' if isinstance(choice, str) else choice
                    for choice in choices
                ]

                text += ", ".join(choicestr)

            action = arg.get("action", "")

            if action:
                text += "\n\n"
                text += f"Action: {action}"

            argtype = arg.get("type", "")

            if argtype:
                text += "\n\n"
                text += f"Type: {argtype.__name__}"

        text += "\n"
        return text.lstrip()

    def make_argumentdoc(self, pathstr: str) -> None:
        from .utils import utils
        from .display import display
        from .files import files

        path = Path(pathstr)

        if (not path.parent.exists()) or (not path.parent.is_dir()):
            utils.msg(f"Invalid path: {pathstr}")
            return

        text = self.get_argtext()
        files.write(path, text)
        msg = f"Saved to {path}"
        display.print(msg)
        utils.msg(msg)

    def show_used_args(self) -> None:
        from .dialogs import Dialog

        items = []

        for attr_name, attr_value in vars(self).items():
            if attr_name not in app.argspec.defaults:
                continue

            if app.argspec.defaults[attr_name] != attr_value:
                value = attr_value

                if isinstance(attr_value, str):
                    if attr_value == "":
                        value = "[Empty string]"
                    else:
                        value = f'"{attr_value}"'

                items.append(f"{attr_name} = {value}")

        if not items:
            Dialog.show_message("No arguments were used")
            return

        Dialog.show_msgbox("Arguments", "\n".join(items))

    def print_arg(self, name: str) -> None:
        from .display import display
        from .dialogs import Dialog

        name = name.lower()

        try:
            arg = getattr(self, name)
        except AttributeError:
            display.print(f"Invalid argument: {name}")
            return

        if arg is None:
            display.print("Invalid argument.")
            return

        if arg == "":
            arg = "[Empty]"

        cv = str(arg)

        if ("\n" in cv) or (len(cv) >= 100):
            Dialog.show_msgbox(f"Arg: {name}", arg)
        else:
            display.print(f"Arg: `{name}` is set to `{arg}`", do_format=True)

    def set_command(self, cmd: str) -> None:
        from .utils import utils
        from .display import display

        if not cmd:
            display.print("Format: [name] [value]")
            return

        name, value = utils.cmd_value(cmd)
        name = name.lower()

        if not name:
            return

        if not value:
            self.print_arg(name)
            return

        value = utils.empty_string(value)

        try:
            arg = getattr(self, name)
        except AttributeError:
            display.print(f"Invalid argument: {name}")
            return

        if arg is None:
            display.print("Invalid argument.")
            return

        vtype = arg.__class__
        new_value: Any = None

        if vtype is str:
            new_value = str(value)
        elif vtype is int:
            try:
                new_value = int(value)
            except BaseException:
                pass
        elif vtype is float:
            try:
                new_value = float(value)
            except BaseException:
                pass
        elif vtype is bool:
            if utils.is_bool_true(value):
                new_value = True
            elif utils.is_bool_false(value):
                new_value = False
        elif vtype is list:
            new_value = utils.get_list(value)

        if new_value is None:
            display.print("Invalid value.")
            return

        if arg == new_value:
            display.print("Already set to that.")
            return

        setattr(self, name, new_value)
        svalue = new_value

        if svalue == "":
            svalue = "[Empty]"

        display.print(f"Arg: `{name}` set to `{svalue}`", do_format=True)

    def load_argfile(self) -> None:
        argfile = app.arguments.args.argfile
        text = ""

        if argfile and argfile.startswith(("http://", "https://")):
            try:
                with urllib.request.urlopen(argfile, timeout=10) as response:
                    text = response.read().decode("utf-8")
            except Exception as e:
                from .utils import utils

                utils.msg(f"Failed to load remote argfile: {e}")
                return
        else:
            if argfile:
                path = Path(argfile)
            else:
                name = app.manifest["program"]
                path = Path(appdirs.user_config_dir(), name, "args.txt")

            if not path.exists():
                return

            text = path.read_text(encoding="utf-8")

        file_args = shlex.split(text, comments=True)
        combined_args = file_args + sys.argv[1:]
        app.arguments.args = app.arguments.parser.parse_args(combined_args)

    def filter_args(self, text: str) -> list[str]:
        raw_words = text.split(" ")

        words = [
            clean_w
            for w in raw_words
            if (clean_w := "".join(filter(str.isalnum, w)).lower())
            and len(clean_w) >= shared.meta_min_length
            and clean_w not in shared.meta_exclude
        ]

        def check_key(key: str) -> bool:
            if key == "string_arg":
                return False

            arg = app.argspec.arguments[key]
            info = arg["help"].lower()
            kl = key.lower()

            for w in words:
                if (w in kl) or (kl in w):
                    return True

            info_words = list(filter(None, info.split(" ")))

            for w in words:
                if w in info_words:
                    return True

            return False

        matches = [k for k in app.argspec.arguments if check_key(k)]

        if not matches:
            return []

        items = []

        for key in matches:
            arg = app.argspec.arguments[key]
            item = f"Argument: {key}\nInfo: {arg['help']}"
            items.append(item)

        return items

    def meta(self, text: str) -> None:
        from .models import models
        from .display import display

        items = self.filter_args(text)
        args = "\n\n".join(items)
        args_path = str(app.save_temp_file(args))
        prepend = app.lang("meta_internal")
        tab_id = display.current_tab

        obj = {
            "text": text,
            "prepend": prepend,
            "tab_id": tab_id,
            "files": [args_path],
        }

        models.stream(obj)


args = Args()
