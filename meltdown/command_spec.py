from __future__ import annotations

# Standard
from typing import Any
from collections.abc import Callable

# Modules
from .app import app
from .config import config
from .args import args
from .display import display
from .models import models
from .session import session
from .logs import logs
from .widgets import widgets
from .modelcontrol import modelcontrol
from .filecontrol import filecontrol
from .inputcontrol import inputcontrol
from .commands import commands
from .output import Output
from .keyboard import keyboard
from .utils import utils
from .autoscroll import autoscroll
from .itemops import itemops
from .upload import upload
from .signals import signals
from .close import close
from .delete import delete
from .summarize import summarize
from .system_prompt import system_prompt
from .fragments_prompt import fragments_prompt
from .findmanager import findmanager
from .formats import formats
from .menumanager import menumanager
from .variables import variables
from .tasks import tasks
from .lockets import lockets
from .next import next_fns
from .tooltools import tooltools
from .scripts import scripts
from .listfiles import listfiles
from .characters import characters


class DuplicateCommandError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Duplicate command: {key}"

    def __str__(self) -> str:
        return self.message


class MissingInfoError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Missing info for command: {key}"

    def __str__(self) -> str:
        return self.message


class DuplicateInfoError(Exception):
    def __init__(self, key: str) -> None:
        self.message = f"Duplicate info for command: {key}"

    def __str__(self) -> str:
        return self.message


class CommandSpec:
    def __init__(self) -> None:
        self.force = "Use 'force' to force"
        self.delcmd = "You can use a specific number, or words like 'first' and 'last'"
        self.optdelay = "Optional delay in seconds"
        self.autoscroll = "Optional up or down argument"
        self.helpcmd = "You can filter by text"
        self.state_info = "You can provide a file name. You can use 'last'"
        self.upload_info = "Optional 'all' or 'last' argument"
        self.infos: list[str] = []
        self.commands: dict[str, Any] = {}
        self.add_commands()

    def add_cmd(
        self, key: str, info: str, action: Callable[..., Any], **kwargs: Any
    ) -> None:
        if key in self.commands:
            raise DuplicateCommandError(key)

        if not info:
            raise MissingInfoError(key)

        if info in self.infos:
            raise DuplicateInfoError(key)

        self.commands[key] = {
            "info": info,
            "action": action,
            **kwargs,
        }

        self.infos.append(info)

    def add_commands(self) -> None:
        self.add_cmd(
            "clear",
            "Clear all conversation messages from the current tab",
            lambda a=None: display.clear(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "clearinput",
            "Clear the user input box and remove any attached files",
            lambda a=None: inputcontrol.full_clear(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "exit",
            "Exit the application completely",
            lambda a=None: app.exit(a),
            extra=self.optdelay,
            type=int,
        )

        self.add_cmd(
            "like",
            "Send positive feedback (like) for the AI's most recent response",
            lambda a=None: display.react_like(),
        )

        self.add_cmd(
            "dislike",
            "Send negative feedback (dislike) for the AI's most recent response",
            lambda a=None: display.react_dislike(),
        )

        self.add_cmd(
            "cancelexit",
            "Cancel a pending application exit if a delay was specified",
            lambda a=None: app.cancel_exit(True),
        )

        self.add_cmd(
            "compact",
            "Toggle compact UI mode to reduce vertical spacing between items",
            lambda a=None: app.toggle_compact(),
        )

        self.add_cmd(
            "log",
            "Open the log menu to view or export conversation history",
            lambda a=None: logs.menu(),
        )

        self.add_cmd(
            "logtext",
            "Save the current conversation history to a raw text file",
            lambda a=None: logs.to_text(name=a),
            type=str,
        )

        self.add_cmd(
            "logtext2",
            "Save the current conversation history to a raw text file, toggling AI thoughts visibility",
            lambda a=None: logs.to_text(name=a, thoughts="toggle"),
            type=str,
        )

        self.add_cmd(
            "logjson",
            "Save the current conversation history to a JSON structured file",
            lambda a=None: logs.to_json(name=a),
            type=str,
        )

        self.add_cmd(
            "logjson2",
            "Save the current conversation history to a JSON file, toggling AI thoughts visibility",
            lambda a=None: logs.to_json(name=a, thoughts="toggle"),
            type=str,
        )

        self.add_cmd(
            "logmarkdown",
            "Save the current conversation history to a formatted Markdown file",
            lambda a=None: logs.to_markdown(name=a),
            type=str,
        )

        self.add_cmd(
            "logmarkdown2",
            "Save the current conversation history to a Markdown file, toggling AI thoughts visibility",
            lambda a=None: logs.to_markdown(name=a, thoughts="toggle"),
            type=str,
        )

        self.add_cmd(
            "logtextall",
            "Save all open conversations across all tabs to individual text files",
            lambda a=None: logs.to_text(True),
        )

        self.add_cmd(
            "logtextall2",
            "Save all open conversations to individual text files, toggling AI thoughts visibility",
            lambda a=None: logs.to_text(True, thoughts="toggle"),
        )

        self.add_cmd(
            "logjsonall",
            "Save all open conversations across all tabs to individual JSON files",
            lambda a=None: logs.to_json(True),
        )

        self.add_cmd(
            "logjsonall2",
            "Save all open conversations to individual JSON files, toggling AI thoughts visibility",
            lambda a=None: logs.to_json(True, thoughts="toggle"),
        )

        self.add_cmd(
            "logmarkdownall",
            "Save all open conversations across all tabs to individual Markdown files",
            lambda a=None: logs.to_markdown(True),
        )

        self.add_cmd(
            "logmarkdownall2",
            "Save all open conversations to individual Markdown files, toggling AI thoughts visibility",
            lambda a=None: logs.to_markdown(True, thoughts="toggle"),
        )

        self.add_cmd(
            "resize",
            "Resize the application window (e.g., provide dimensions like '800x600')",
            lambda a=None: app.resize(a),
            type=str,
        )

        self.add_cmd(
            "stop",
            "Immediately interrupt and stop the current AI response stream",
            lambda a=None: widgets.stop_stream(),
        )

        self.add_cmd(
            "top",
            "Scroll the conversation view completely to the top",
            lambda a=None: display.to_top(),
        )

        self.add_cmd(
            "bottom",
            "Scroll the conversation view completely to the bottom",
            lambda a=None: display.to_bottom(),
        )

        self.add_cmd(
            "maximize",
            "Toggle maximizing the application window to fill the screen",
            lambda a=None: app.toggle_maximize(),
        )

        self.add_cmd(
            "close",
            "Close the currently active conversation tab",
            lambda a=None: close.close(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeothers",
            "Close all conversation tabs except the currently active one",
            lambda a=None: close.close_others(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeall",
            "Close all currently open conversation tabs",
            lambda a=None: close.close_all(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeold",
            "Close tabs that have been inactive for a while",
            lambda a=None: close.close_old(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeoldest",
            "Close the oldest active conversation tab",
            lambda a=None: close.close_oldest(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeempty",
            "Close all tabs that have no conversation history",
            lambda a=None: close.close_empty(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closepins",
            "Close all conversation tabs that are currently pinned",
            lambda a=None: close.close_pins(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closenormal",
            "Close all normal (unpinned) conversation tabs",
            lambda a=None: close.close_normal(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeleft",
            "Close all tabs located to the left of the currently active tab",
            lambda a=None: close.close_left(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closeright",
            "Close all tabs located to the right of the currently active tab",
            lambda a=None: close.close_right(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closepicked",
            "Open a menu to pick specific conversation tabs to close",
            lambda a=None: close.close_picked(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "closehalf",
            "Close the first half of all open conversation tabs",
            lambda a=None: close.close_half(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "refresh",
            "Refresh and redraw the current conversation tab UI",
            lambda a=None: display.refresh(),
        )

        self.add_cmd(
            "replay",
            "Replay the conversation history one message at a time (useful for debugging)",
            lambda a=None: display.replay(),
        )

        self.add_cmd(
            "stream",
            "Simulate streaming the conversation history for debugging. Accepts a seed to get predictable results",
            lambda a=None: models.simulate_stream(seed=a),
            type=str,
        )

        self.add_cmd(
            "new",
            "Open a new, empty conversation tab. Optionally provide a name",
            lambda a=None: display.new_tab(name=a),
            type=str,
        )

        self.add_cmd(
            "newstart",
            "Open a new conversation tab at the beginning of the tab list",
            lambda a=None: display.new_tab(name=a, position="start"),
            type=str,
        )

        self.add_cmd(
            "about",
            "Show the 'About' dialog with application information",
            lambda a=None: app.show_about(),
        )

        self.add_cmd(
            "help",
            "Show the general help overview dialog",
            lambda a=None: app.show_help("overview", a),
            extra=self.helpcmd,
            type=str,
        )

        self.add_cmd(
            "commands",
            "Show the documentation dialog listing all available commands",
            lambda a=None: app.show_help("commands", a),
            extra=self.helpcmd,
            type=str,
        )

        self.add_cmd(
            "arguments",
            "Show the documentation dialog detailing command line arguments",
            lambda a=None: app.show_help("arguments", a),
            extra=self.helpcmd,
            type=str,
        )

        self.add_cmd(
            "scripts",
            "Show the documentation dialog detailing script functions",
            lambda a=None: app.show_help("scripts", a),
            extra=self.helpcmd,
            type=str,
        )

        self.add_cmd(
            "running",
            "List all running scripts and their tab IDs",
            lambda a=None: scripts.show_running(),
        )

        self.add_cmd(
            "scriptsmenu",
            "Open the scripts menu to show a list of available and running scripts",
            lambda a=None: scripts.menu(),
        )

        self.add_cmd(
            "stopscripts",
            "Stop all running scripts",
            lambda a=None: scripts.stop_all(),
        )

        self.add_cmd(
            "stopscript",
            "Stop a specific script by providing its tab ID",
            lambda a=None: scripts.stop_script(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "keyboard",
            "Show the documentation dialog for keyboard shortcuts",
            lambda a=None: app.show_help("keyboard", a),
            extra=self.helpcmd,
            type=str,
        )

        self.add_cmd(
            "list",
            "Display a searchable list of all open tabs to quickly navigate",
            lambda a=None: display.show_tab_list(),
        )

        self.add_cmd(
            "find",
            "Search for a specific text string within the current tab",
            lambda a=None: findmanager.find(query=a),
            type=str,
        )

        self.add_cmd(
            "findall",
            "Search for a specific text string across all open tabs",
            lambda a=None: findmanager.find_all(a),
            type=str,
        )

        self.add_cmd(
            "findallprev",
            "Search backwards for a text string across all open tabs",
            lambda a=None: findmanager.find_all(a, reverse=True),
            type=str,
        )

        self.add_cmd(
            "first",
            "Navigate to the first tab in the tab bar",
            lambda a=None: display.select_first_tab(),
        )

        self.add_cmd(
            "last",
            "Navigate to the last tab in the tab bar",
            lambda a=None: display.select_last_tab(),
        )

        self.add_cmd(
            "middle",
            "Navigate to the tab situated in the middle of the tab bar",
            lambda a=None: display.select_middle_tab(),
        )

        self.add_cmd(
            "config",
            "Open the configuration menu, or view/set/reset specific config values",
            lambda a=None: config.command(a),
            type=str,
        )

        self.add_cmd(
            "session",
            "Open the session management menu",
            lambda a=None: session.menu(),
        )

        self.add_cmd(
            "reset",
            "Reset all configuration settings to their default values",
            lambda a=None: config.reset(force=a),
            extra=self.force,
            type="force",
        )

        self.add_cmd(
            "copytext",
            "Copy the current conversation formatted as raw text to the clipboard",
            lambda a=None: formats.copy_text(),
        )

        self.add_cmd(
            "copyjson",
            "Copy the current conversation formatted as JSON to the clipboard",
            lambda a=None: formats.copy_json(),
        )

        self.add_cmd(
            "copymarkdown",
            "Copy the current conversation formatted as Markdown to the clipboard",
            lambda a=None: formats.copy_markdown(),
        )

        self.add_cmd(
            "viewtext",
            "View the current conversation formatted as raw text",
            lambda a=None: formats.view_text(),
        )

        self.add_cmd(
            "viewjson",
            "View the current conversation formatted as JSON",
            lambda a=None: formats.view_json(),
        )

        self.add_cmd(
            "viewmarkdown",
            "View the current conversation formatted as Markdown",
            lambda a=None: formats.view_markdown(),
        )

        self.add_cmd(
            "move",
            "Move the current tab to the start or end of the tab bar",
            lambda a=None: display.move_tab(),
        )

        self.add_cmd(
            "tab",
            "Navigate directly to a tab by providing its exact number or name",
            lambda a=None: display.select_tab_by_string(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "fullscreen",
            "Toggle full-screen mode for the application",
            lambda a=None: app.toggle_fullscreen(),
        )

        self.add_cmd(
            "findprev",
            "Navigate to the previous occurrence of the active search match",
            lambda a=None: findmanager.find_prev(),
        )

        self.add_cmd(
            "findnext",
            "Navigate to the next occurrence of the active search match",
            lambda a=None: findmanager.find_next(),
        )

        self.add_cmd(
            "scrollup",
            "Scroll the conversation view upwards",
            lambda a=None: display.scroll_up(disable_autoscroll=True),
        )

        self.add_cmd(
            "scrollupmore",
            "Scroll the conversation view upwards by a larger amount",
            lambda a=None: display.scroll_up(more=True, disable_autoscroll=True),
        )

        self.add_cmd(
            "scrolldown",
            "Scroll the conversation view downwards",
            lambda a=None: display.scroll_down(disable_autoscroll=True),
        )

        self.add_cmd(
            "scrolldownmore",
            "Scroll the conversation view downwards by a larger amount",
            lambda a=None: display.scroll_down(more=True, disable_autoscroll=True),
        )

        self.add_cmd(
            "context",
            "Open the context management list for the current tab",
            lambda a=None: widgets.show_context(),
        )

        self.add_cmd(
            "left",
            "Navigate to the tab immediately to the left",
            lambda a=None: display.tab_left(),
        )

        self.add_cmd(
            "right",
            "Navigate to the tab immediately to the right",
            lambda a=None: display.tab_right(),
        )

        self.add_cmd(
            "moveleft",
            "Shift the position of the current tab one spot to the left",
            lambda a=None: display.move_tab_left(),
        )

        self.add_cmd(
            "moveright",
            "Shift the position of the current tab one spot to the right",
            lambda a=None: display.move_tab_right(),
        )

        self.add_cmd(
            "movestart",
            "Move the current tab to the very beginning of the tab bar",
            lambda a=None: display.move_tab_to_start(),
        )

        self.add_cmd(
            "moveend",
            "Move the current tab to the very end of the tab bar",
            lambda a=None: display.move_tab_to_end(),
        )

        self.add_cmd(
            "main",
            "Show the main application menu",
            lambda a=None: widgets.show_main_menu(),
        )

        self.add_cmd(
            "savesession",
            "Save the current state of all tabs as a session file",
            lambda a=None: session.save_state(name=a),
            extra=self.state_info,
            type=str,
        )

        self.add_cmd(
            "loadsession",
            "Load a previously saved session file, restoring its tabs",
            lambda a=None: session.load_state(name=a),
            extra=self.state_info,
            type=str,
        )

        self.add_cmd(
            "saveconfig",
            "Save the current configuration settings to a specific file",
            lambda a=None: config.save_state(name=a),
            extra=self.state_info,
            type=str,
        )

        self.add_cmd(
            "loadconfig",
            "Load configuration settings from a specific file",
            lambda a=None: config.load_state(name=a),
            extra=self.state_info,
            type=str,
        )

        self.add_cmd(
            "copyall",
            "Copy all text from the current conversation tab to the clipboard",
            lambda a=None: display.copy_output(),
        )

        self.add_cmd(
            "selectall",
            "Highlight and select all text in the current tab",
            lambda a=None: display.select_output(),
        )

        self.add_cmd(
            "deselect",
            "Clear any text selection in the current tab",
            lambda a=None: display.deselect_output(),
        )

        self.add_cmd(
            "models",
            "Open the model selection and management menu",
            lambda a=None: modelcontrol.edit_models(),
        )

        self.add_cmd(
            "addmodel",
            "Add a new AI model configuration",
            lambda a=None: modelcontrol.edit_models_add(a),
            type=str,
        )

        self.add_cmd(
            "recent",
            "Show a menu of recently used AI models",
            lambda a=None: modelcontrol.show_recent(),
        )

        self.add_cmd(
            "files",
            "Open the file attachment management interface",
            lambda a=None: filecontrol.edit_files(),
        )

        self.add_cmd(
            "browse",
            "Open a file browser to select files to attach",
            lambda a=None: filecontrol.browse(),
        )

        self.add_cmd(
            "usetab",
            "Attach the contents of the current tab as context for the prompt",
            lambda a=None: filecontrol.tab_picked(),
        )

        self.add_cmd(
            "picktab",
            "Open a menu to pick another tab to attach as context",
            lambda a=None: filecontrol.pick_tab(None),
        )

        self.add_cmd(
            "palette",
            "Open the command palette to search and execute commands",
            lambda a=None: commands.show_palette(),
        )

        self.add_cmd(
            "rename",
            "Rename the current tab. Optionally provide the new name as an argument",
            lambda a=None: display.rename_tab(name=a),
            type=str,
        )

        self.add_cmd(
            "prompt",
            "Open a new tab and immediately submit the provided prompt",
            lambda a=None: inputcontrol.prompt_command(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "promptforce",
            "Open a new tab and force submission of the prompt, bypassing checks",
            lambda a=None: inputcontrol.prompt_command(a, True),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "write",
            "Fill the input box with the specified text prompt without submitting",
            lambda a=None: inputcontrol.write(text=a),
            type=str,
        )

        self.add_cmd(
            "writemax",
            "Fill the input box with the specified text and maximize the window",
            lambda a=None: inputcontrol.write(text=a, maxed=True),
            type=str,
        )

        self.add_cmd(
            "type",
            "Directly set the input box content to the exact specified text",
            lambda a=None: inputcontrol.set(text=a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "sleep",
            "Pause command execution for a specified number of seconds",
            lambda a=None: None,
            type=float,
            arg_req=True,
            skip_palette=True,
        )

        self.add_cmd(
            "hide",
            "Close all active dialogs, menus, and popups",
            lambda a=None: app.hide_all(),
        )

        self.add_cmd(
            "printconfig",
            "Print all active configuration settings to the conversation",
            lambda a=None: config.print_config(),
        )

        self.add_cmd(
            "bigger",
            "Increase the application font size",
            lambda a=None: display.increase_font(),
        )

        self.add_cmd(
            "smaller",
            "Decrease the application font size",
            lambda a=None: display.decrease_font(),
        )

        self.add_cmd(
            "font",
            "Set the application font size to a specific value",
            lambda a=None: display.set_font_size(a),
            type=str,
        )

        self.add_cmd(
            "fontfamily",
            "Set the application font family to a specific font name",
            lambda a=None: display.pick_font_family(a),
            type=str,
        )

        self.add_cmd(
            "resetfont",
            "Reset the font size and family to their default values",
            lambda a=None: display.reset_font(),
        )

        self.add_cmd(
            "togglescroll",
            "Toggle between scrolling to the top and bottom of the view",
            lambda a=None: display.toggle_scroll(),
        )

        self.add_cmd(
            "stats",
            "Show internal application statistics and diagnostic info",
            lambda a=None: app.stats(),
        )

        self.add_cmd(
            "memory",
            "Show current memory usage statistics for the application",
            lambda a=None: app.show_memory(),
        )

        self.add_cmd(
            "started",
            "Show the total uptime since the application started",
            lambda a=None: app.show_started(),
        )

        self.add_cmd(
            "sticky",
            "Toggle window always-on-top (sticky) mode",
            lambda a=None: app.toggle_sticky(),
        )

        self.add_cmd(
            "commandoc",
            "Generate a markdown file documenting all available commands",
            lambda a=None: commands.make_commandoc(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "argumentdoc",
            "Generate a markdown file documenting all command-line arguments",
            lambda a=None: args.make_argumentdoc(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "keyboardoc",
            "Generate a markdown file documenting all keyboard shortcuts",
            lambda a=None: keyboard.make_keyboardoc(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "active",
            "Navigate to the tab that is currently actively streaming a response",
            lambda a=None: display.select_active_tab(),
        )

        self.add_cmd(
            "system",
            "Open the editor to modify the current system prompt",
            lambda a=None: system_prompt.write(a),
            type=str,
        )

        self.add_cmd(
            "fragments",
            "Open the editor to modify prompt fragments",
            lambda a=None: fragments_prompt.write(),
        )

        self.add_cmd(
            "more",
            "Open the 'More' supplementary actions menu",
            lambda a=None: menumanager.more_menu.show(),
        )

        self.add_cmd(
            "tabmenu",
            "Open the context menu for managing the current tab",
            lambda a=None: menumanager.tab_menu.show(),
        )

        self.add_cmd(
            "fontmenu",
            "Open the font customization menu",
            lambda a=None: menumanager.font_menu.show(),
        )

        self.add_cmd(
            "llamacpp",
            "Open the settings menu for the Llama.cpp integration",
            lambda a=None: menumanager.llamacpp_menu.show(),
        )

        self.add_cmd(
            "openai",
            "Open the settings menu for the OpenAI provider",
            lambda a=None: menumanager.openai_menu.show(),
        )

        self.add_cmd(
            "google",
            "Open the settings menu for the Google Gemini provider",
            lambda a=None: menumanager.google_menu.show(),
        )

        self.add_cmd(
            "anthropic",
            "Open the settings menu for the Anthropic provider",
            lambda a=None: menumanager.anthropic_menu.show(),
        )

        self.add_cmd(
            "moonshot",
            "Open the settings menu for the Moonshot provider",
            lambda a=None: menumanager.moonshot_menu.show(),
        )

        self.add_cmd(
            "openrouter",
            "Open the settings menu for the OpenRouter provider",
            lambda a=None: menumanager.openrouter_menu.show(),
        )

        self.add_cmd(
            "openaikey",
            "Prompt to securely set the OpenAI API key",
            lambda a=None: models.set_openai_key(),
        )

        self.add_cmd(
            "googlekey",
            "Prompt to securely set the Google Gemini API key",
            lambda a=None: models.set_google_key(),
        )

        self.add_cmd(
            "anthropickey",
            "Prompt to securely set the Anthropic API key",
            lambda a=None: models.set_anthropic_key(),
        )

        self.add_cmd(
            "moonshotkey",
            "Prompt to securely set the Moonshot API key",
            lambda a=None: models.set_moonshot_key(),
        )

        self.add_cmd(
            "openrouterkey",
            "Prompt to securely set the OpenRouter API key",
            lambda a=None: models.set_openrouter_key(),
        )

        self.add_cmd(
            "opentext",
            "Open the current conversation in an external text editor",
            lambda a=None: formats.do_open(mode="text", cmd=a),
            type=str,
        )

        self.add_cmd(
            "openjson",
            "Open the current conversation JSON in an external editor",
            lambda a=None: formats.do_open(mode="json", cmd=a),
            type=str,
        )

        self.add_cmd(
            "openmarkdown",
            "Open the current conversation Markdown in an external editor",
            lambda a=None: formats.do_open(mode="markdown", cmd=a),
            type=str,
        )

        self.add_cmd(
            "usetext",
            "Use the current conversation text as input context",
            lambda a=None: formats.do_use("text"),
        )

        self.add_cmd(
            "usejson",
            "Use the current conversation JSON as input context",
            lambda a=None: formats.do_use("json"),
        )

        self.add_cmd(
            "usemarkdown",
            "Use the current conversation Markdown as input context",
            lambda a=None: formats.do_use("markdown"),
        )

        self.add_cmd(
            "submit",
            "Submit the current text in the input box as a prompt",
            lambda a=None: inputcontrol.submit(text=a),
            type=str,
        )

        self.add_cmd(
            "fresh",
            "Submit a prompt starting a fresh context, ignoring conversation history",
            lambda a=None: inputcontrol.submit(text=a, no_history=True, mode="fresh"),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "model",
            "Immediately switch the active AI model by providing its name",
            lambda a=None: modelcontrol.change(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "toggletabs",
            "Toggle the visibility of the tab bar interface",
            lambda a=None: display.toggle_tabs(),
        )

        self.add_cmd(
            "summarize",
            "Generate an AI summary of the current conversation history",
            lambda a=None: summarize.summarize(),
        )

        self.add_cmd(
            "delete",
            "Delete a specific message item from the conversation by its number",
            lambda a=None: delete.delete_items(number=a),
            extra=self.delcmd,
            type=str,
        )

        self.add_cmd(
            "deleteabove",
            "Delete all message items above a specified message number",
            lambda a=None: delete.delete_items(number=a, mode="above"),
            extra=self.delcmd,
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "deletebelow",
            "Delete all message items below a specified message number",
            lambda a=None: delete.delete_items(number=a, mode="below"),
            extra=self.delcmd,
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "deleteothers",
            "Delete all message items except the specified message number",
            lambda a=None: delete.delete_items(number=a, mode="others"),
            extra=self.delcmd,
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "date",
            "Show a popup displaying the current system date and time",
            lambda a=None: app.show_date(),
        )

        self.add_cmd(
            "explain",
            "Ask the AI to explain the currently selected text",
            lambda a=None: Output.explain_selected(),
        )

        self.add_cmd(
            "newexplain",
            "Open a new tab and ask the AI to explain the currently selected text",
            lambda a=None: Output.new_selected(),
        )

        self.add_cmd(
            "search",
            "Perform a web search using the currently selected text",
            lambda a=None: Output.search_selected(),
        )

        self.add_cmd(
            "copy",
            "Copy both the user prompt and AI response from the last exchange",
            lambda a=None: Output.copy_item(last=True),
        )

        self.add_cmd(
            "copyuser",
            "Copy only the user prompt from the last exchange",
            lambda a=None: Output.copy_item("user", last=True),
        )

        self.add_cmd(
            "copyai",
            "Copy only the AI response from the last exchange",
            lambda a=None: Output.copy_item("ai", last=True),
        )

        self.add_cmd(
            "copythoughts",
            "Copy the AI's internal reasoning/thoughts from the last response",
            lambda a=None: Output.copy_item("thoughts", last=True),
        )

        self.add_cmd(
            "args",
            "Display the command-line arguments used to launch the application",
            lambda a=None: args.show_used_args(),
        )

        self.add_cmd(
            "prev",
            "Navigate back to the previously focused tab",
            lambda a=None: display.goto_prev_tab(),
        )

        self.add_cmd(
            "nothing",
            "Perform a no-op (does nothing, used for placeholder bindings)",
            lambda a=None: None,
            skip_palette=True,
        )

        self.add_cmd(
            "random",
            "Populate the input box with a randomly generated creative prompt",
            lambda a=None: utils.random_prompt(),
        )

        self.add_cmd(
            "toggleframe",
            "Toggle the visibility of a specific UI frame element by name",
            lambda a=None: app.toggle_frame(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "showframe",
            "Force show a specific UI frame element by name",
            lambda a=None: app.show_frame_cmd(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "hideframe",
            "Force hide a specific UI frame element by name",
            lambda a=None: app.hide_frame_cmd(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "lastlog",
            "Open the most recently saved log file in a new tab",
            lambda a=None: logs.open_last_log(),
        )

        self.add_cmd(
            "autoscroll",
            "Toggle the automatic scrolling behavior for new incoming text",
            lambda a=None: autoscroll.toggle(a, force=True),
            extra=self.autoscroll,
            type=str,
        )

        self.add_cmd(
            "autoscrollup",
            "Toggle automatic scrolling upwards instead of downwards",
            lambda a=None: autoscroll.toggle("up"),
        )

        self.add_cmd(
            "startautoscroll",
            "Force start the automatic scrolling behavior",
            lambda a=None: autoscroll.start(a),
            extra=self.autoscroll,
            type=str,
        )

        self.add_cmd(
            "autoscrollhard",
            "Auto scroll in persistent mode so it keeps being active",
            lambda a=None: autoscroll.start(a, persistent=True),
            extra=self.autoscroll,
            type=str,
        )

        self.add_cmd(
            "autoscrollstop",
            "Force stop the automatic scrolling behavior",
            lambda a=None: autoscroll.stop(force=True),
        )

        self.add_cmd(
            "faster",
            "Increase the speed of the automatic scrolling behavior",
            lambda a=None: autoscroll.faster(),
        )

        self.add_cmd(
            "slower",
            "Decrease the speed of the automatic scrolling behavior",
            lambda a=None: autoscroll.slower(),
        )

        self.add_cmd(
            "repeat",
            "Re-submit a past prompt, maintaining the history up to that point",
            lambda a=None: itemops.repeat(number=a),
            type=str,
        )

        self.add_cmd(
            "repeatclean",
            "Re-submit a past prompt, but start with a clean, empty history",
            lambda a=None: itemops.repeat(number=a, history_mode="no_history"),
            type=str,
        )

        self.add_cmd(
            "repeatfull",
            "Re-submit a past prompt, including all history up to the present",
            lambda a=None: itemops.repeat(number=a, history_mode="all_history"),
            type=str,
        )

        self.add_cmd(
            "copyitem",
            "Copy the entire contents of a specified past message item",
            lambda a=None: itemops.copy(number=a),
            type=str,
        )

        self.add_cmd(
            "selectitem",
            "Highlight and select the text of a specified past message item",
            lambda a=None: itemops.select(number=a),
            type=str,
        )

        self.add_cmd(
            "use",
            "Insert the text of a specified past message item into the input box",
            lambda a=None: itemops.use_item(number=a),
            type=str,
        )

        self.add_cmd(
            "info",
            "Display detailed metadata and information about a specific message item",
            lambda a=None: itemops.show_info(number=a),
            type=str,
        )

        self.add_cmd(
            "profile",
            "Open the user profile configuration menu",
            lambda a=None: app.open_profile(),
        )

        self.add_cmd(
            "portrait",
            "Display the visual portrait associated with the active AI persona",
            lambda a=None: app.show_portrait(),
        )

        self.add_cmd(
            "describe",
            "Request the AI to visually describe the current state or an image",
            lambda a=None: app.describe(),
        )

        self.add_cmd(
            "theme",
            "Open the theme selection menu to change application colors",
            lambda a=None: app.pick_theme(a),
            type=str,
        )

        self.add_cmd(
            "size",
            "Display character counts and length metrics for the current tab",
            lambda a=None: display.show_size(),
        )

        self.add_cmd(
            "information",
            "Show a general information dialog about the current context",
            lambda a=None: app.show_info(),
        )

        self.add_cmd(
            "upload",
            f"Open the upload menu to send the conversation to Melt. {self.upload_info}",
            lambda a=None: upload.upload_picker(mode=a),
            type=str,
        )

        self.add_cmd(
            "uploadfull",
            f"Start a full comprehensive upload process for the conversation. {self.upload_info}",
            lambda a=None: upload.upload_picker(mode=a, full=True),
            type=str,
        )

        self.add_cmd(
            "uploadmarkdown",
            f"Upload the conversation formatted as Markdown to a hosting service. {self.upload_info}",
            lambda a=None: upload.upload(mode=a, format_="markdown"),
            type=str,
        )

        self.add_cmd(
            "uploadraw",
            f"Upload the raw conversation data to a hosting service. {self.upload_info}",
            lambda a=None: upload.upload(mode=a, format_="raw"),
            type=str,
        )

        self.add_cmd(
            "uploadjson",
            f"Upload the conversation formatted as JSON to a hosting service. {self.upload_info}",
            lambda a=None: upload.upload(mode=a, format_="json"),
            type=str,
        )

        self.add_cmd(
            "uploadtext",
            f"Upload the conversation formatted as plain text to a hosting service. {self.upload_info}",
            lambda a=None: upload.upload(mode=a, format_="text"),
            type=str,
        )

        self.add_cmd(
            "count",
            "Count and display the total number of open tabs and message items",
            lambda a=None: app.count(),
        )

        self.add_cmd(
            "signal",
            "Trigger a specific internal application signal by its identifier name",
            lambda a=None: signals.run(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "arg",
            "Set or override a command-line argument during application runtime",
            lambda a=None: args.set_command(a),
            type=str,
        )

        self.add_cmd(
            "setvar",
            "Set a custom variable (e.g., `/setvar x 10` sets `$x` to 10)",
            lambda a=None: variables.set_variable(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "unsetvar",
            "Remove a previously set custom variable",
            lambda a=None: variables.unset_variable(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "readvar",
            "Display the current value of a specific custom variable",
            lambda a=None: variables.read_variable(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "vars",
            "Display a list of all currently set custom variables and their values",
            lambda a=None: variables.read_variables(),
        )

        self.add_cmd(
            "print",
            "Print a message to the application display with markdown formatting",
            lambda a=None: display.print(a, do_format=True),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "rawprint",
            "Print a raw text message to the application display without formatting",
            lambda a=None: display.print(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "pin",
            "Pin the current tab to prevent it from being easily closed",
            lambda a=None: display.pin(),
        )

        self.add_cmd(
            "unpin",
            "Unpin the current tab, allowing normal closure",
            lambda a=None: display.unpin(),
        )

        self.add_cmd(
            "togglepin",
            "Toggle the pinned status of the current tab",
            lambda a=None: display.toggle_pin(),
        )

        self.add_cmd(
            "pins",
            "Show a filtered list displaying only currently pinned tabs",
            lambda a=None: display.show_tab_list(mode="pins"),
        )

        self.add_cmd(
            "sortpins",
            "Reorder the tab bar to place all pinned tabs at the beginning",
            lambda a=None: display.sort_pins(mode="start"),
        )

        self.add_cmd(
            "sortpinsend",
            "Reorder the tab bar to place all pinned tabs at the end",
            lambda a=None: display.sort_pins(mode="end"),
        )

        self.add_cmd(
            "image",
            "Generate an image using the AI based on the provided prompt string",
            lambda a=None: models.generate_image(
                prompt=a, files=filecontrol.get(True)
            ),
            type=str,
        )

        self.add_cmd(
            "setalias",
            "Create a command alias (e.g., `/setalias mycmd /clearinput`)",
            lambda a=None: commands.set_alias(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "unsetalias",
            "Remove a previously created command alias",
            lambda a=None: commands.unset_alias(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "readalias",
            "Display the target command sequence for a specific alias",
            lambda a=None: commands.read_alias(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "say",
            "Output the provided text exactly as it is, without processing",
            lambda a=None: display.say(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "program",
            "Execute an external program, passing the last AI response as input",
            lambda a=None: itemops.run_program(program=a),
            type=str,
        )

        self.add_cmd(
            "notify",
            "Trigger a system desktop notification displaying a custom message",
            lambda a=None: app.notify(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "filter",
            "Filter the visible conversation items by matching specific text",
            lambda a=None: display.filter_text(None, a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "randomconfig",
            "Randomize a subset of non-critical configuration settings for fun",
            lambda a=None: config.randomize(),
        )

        self.add_cmd(
            "enabletasks",
            "Enable the execution of scheduled or background automatic tasks",
            lambda a=None: tasks.enable(),
        )

        self.add_cmd(
            "disabletasks",
            "Disable the execution of scheduled or background automatic tasks",
            lambda a=None: tasks.disable(),
        )

        self.add_cmd(
            "snippets",
            "Print the total count of loaded code or text snippets",
            lambda a=None: display.count_snippets(),
        )

        self.add_cmd(
            "locket",
            "Query or retrieve information from a saved memory locket",
            lambda a=None: lockets.ask(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "next",
            "Queue a prompt to be executed automatically after the current one finishes",
            lambda a=None: next_fns.action(a),
            type=str,
        )

        self.add_cmd(
            "itemup",
            "Scroll the view to focus on the message item immediately above",
            lambda a=None: display.scroll_item_up(),
        )

        self.add_cmd(
            "itemdown",
            "Scroll the view to focus on the message item immediately below",
            lambda a=None: display.scroll_item_down(),
        )

        self.add_cmd(
            "metacmds",
            "Request the AI to analyze and explain the available system commands",
            lambda a=None: commands.meta(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "metargs",
            "Request the AI to analyze and explain the available command arguments",
            lambda a=None: args.meta(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "alltools",
            "Enable all available AI agent tools globally",
            lambda a=None: tooltools.enable_all(),
        )

        self.add_cmd(
            "notools",
            "Disable all available AI agent tools globally",
            lambda a=None: tooltools.disable_all(),
        )

        self.add_cmd(
            "enablesearchtool",
            "Enable the web search tool for the AI agent",
            lambda a=None: tooltools.enable("search"),
        )

        self.add_cmd(
            "disablesearchtool",
            "Disable the web search tool for the AI agent",
            lambda a=None: tooltools.disable("search"),
        )

        self.add_cmd(
            "togglesearchtool",
            "Toggle the enabled state of the web search tool",
            lambda a=None: tooltools.toggle("search"),
        )

        self.add_cmd(
            "enableimagetool",
            "Enable the image generation tool for the AI agent",
            lambda a=None: tooltools.enable("image"),
        )

        self.add_cmd(
            "disableimagetool",
            "Disable the image generation tool for the AI agent",
            lambda a=None: tooltools.disable("image"),
        )

        self.add_cmd(
            "toggleimagetool",
            "Toggle the enabled state of the image generation tool",
            lambda a=None: tooltools.toggle("image"),
        )

        self.add_cmd(
            "enablememorytool",
            "Enable the long-term memory locket tool for the AI agent",
            lambda a=None: tooltools.enable("memory"),
        )

        self.add_cmd(
            "disablememorytool",
            "Disable the long-term memory locket tool for the AI agent",
            lambda a=None: tooltools.disable("memory"),
        )

        self.add_cmd(
            "togglememorytool",
            "Toggle the enabled state of the long-term memory locket tool",
            lambda a=None: tooltools.toggle("memory"),
        )

        self.add_cmd(
            "enabledocumenttool",
            "Enable the document reading and parsing tool for the AI agent",
            lambda a=None: tooltools.enable("document"),
        )

        self.add_cmd(
            "disabledocumenttool",
            "Disable the document reading and parsing tool for the AI agent",
            lambda a=None: tooltools.disable("document"),
        )

        self.add_cmd(
            "toggledocumenttool",
            "Toggle the enabled state of the document reading tool",
            lambda a=None: tooltools.toggle("document"),
        )

        self.add_cmd(
            "showsystem",
            "Display the fully rendered system prompt currently driving the AI",
            lambda a=None: system_prompt.show_system(),
        )

        self.add_cmd(
            "lastmodel",
            "Switch the active model back to the previously used model in this tab",
            lambda a=None: modelcontrol.last_model(),
        )

        self.add_cmd(
            "back",
            "Navigate back to the tab that was active before the current one",
            lambda a=None: display.go_back(),
        )

        self.add_cmd(
            "fork",
            "Create a new tab referencing the current one and execute a new prompt",
            lambda a=None: display.fork_tab(text=a),
            type=str,
        )

        self.add_cmd(
            "forkfirst",
            "Create a new tab referencing the first message and execute a prompt",
            lambda a=None: display.fork_tab(text=a, mode="first"),
            type=str,
        )

        self.add_cmd(
            "forklast",
            "Create a new tab referencing the last message and execute a prompt",
            lambda a=None: display.fork_tab(text=a, mode="last"),
            type=str,
        )

        self.add_cmd(
            "script",
            "Execute a registered Python script by providing its filename",
            lambda a=None: scripts.run(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "openscript",
            "Open a registered Python script file in the editor to view its code",
            lambda a=None: scripts.open(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "makescript",
            "Generate a new Python script to automate in-app tasks based on a prompt",
            lambda a=None: scripts.make_script(a),
            type=str,
            arg_req=True,
        )

        self.add_cmd(
            "listscripts",
            "List all available script files",
            lambda a=None: listfiles.list_scripts(a),
            type=str,
        )

        self.add_cmd(
            "listimages",
            "List all available image files",
            lambda a=None: listfiles.list_images(a),
            type=str,
        )

        self.add_cmd(
            "listdocuments",
            "List all available document files",
            lambda a=None: listfiles.list_documents(a),
            type=str,
        )

        self.add_cmd(
            "liststash",
            "List all available stash files",
            lambda a=None: listfiles.list_stash(a),
            type=str,
        )

        self.add_cmd(
            "listlogs",
            "List all available log files",
            lambda a=None: listfiles.list_logs(a),
            type=str,
        )

        self.add_cmd(
            "listconfigs",
            "List all available configuration files",
            lambda a=None: listfiles.list_configs(a),
            type=str,
        )

        self.add_cmd(
            "listsessions",
            "List all available session files",
            lambda a=None: listfiles.list_sessions(a),
            type=str,
        )

        self.add_cmd(
            "pdf",
            "Make a PDF document of the current conversation and save it to the documents folder",
            lambda a=None: logs.make_pdf(name=a),
            extra=self.state_info,
            type=str,
        )

        self.add_cmd(
            "showportrait",
            "Show the portrait of the character in the corner",
            lambda a=None: characters.reveal_portrait(name=a),
            type=str,
        )

        self.add_cmd(
            "lastportrait",
            "Show the portrait of the character from the last message",
            lambda a=None: characters.reveal_portrait(last=True),
        )


command_spec = CommandSpec()
