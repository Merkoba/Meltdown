from __future__ import annotations

# Standard
import os
import sys
import json
import shlex
import shutil
import signal
import pkgutil
import tempfile
import platform
import importlib
import urllib.parse
import tkinter as tk
import subprocess
from pathlib import Path
from typing import Any, TYPE_CHECKING

# Libraries
import psutil  # type: ignore
import urllib.request
from rich.console import Console
from tkinterdnd2 import TkinterDnD  # type: ignore
from tkinter import filedialog
from PIL import Image, ImageTk

# Modules
from .utils import utils
from .argspec import ArgSpec
from .argparser import ArgParser
from . import themes as themes_pkg

if TYPE_CHECKING:
    from .themes.theme import Theme
    from .langs.language import Language


class App:
    # The saved API keys are exported to these for the model libraries
    key_env_names = (
        "OPENAI_API_KEY",
        "GOOGLE_API_KEY",
        "ANTHROPIC_API_KEY",
        "MOONSHOT_API_KEY",
        "OPENROUTER_API_KEY",
    )

    def __init__(self) -> None:
        self.here = Path(__file__).parent.expanduser().resolve()
        self.key_env = {name: os.environ.get(name) for name in self.key_env_names}
        manifest_path = Path(self.here, "manifest.json")

        try:
            with manifest_path.open("r", encoding="utf-8") as file:
                self.manifest = json.load(file)
        except BaseException:
            console = Console()
            console.print("Error parsing manifest.json")
            sys.exit(1)

        self.argspec = ArgSpec(self.manifest)
        self.arguments = ArgParser(self.manifest, self.argspec.arguments)
        self.english: Language
        self.language: Language
        self.language_str: str
        self.set_language()
        self.root: tk.Tk
        self.main_frame: tk.Frame
        self.theme: Theme
        self.sticky = False
        self.exit_delay = 100
        self.exit_after: str = ""
        self.streaming = False
        self.stop_requested = False
        self.checks_delay = 200
        self.autorun_delay = 250
        self.geometry_delay = 500
        self.check_geometry_after = ""
        self.min_geometry_change = 2
        self.last_width = 0
        self.last_height = 0
        self.compact_enabled = False
        self.close_enabled = True
        self.clear_enabled = True
        self.time_started = 0.0
        self.top_frame_enabled = True
        self.details_1_frame_enabled = True
        self.details_2_frame_enabled = True
        self.file_frame_enabled = True
        self.input_frame_enabled = True
        self.default_theme = "grey"
        self.running = True

    def clear_geometry_after(self) -> None:
        if self.check_geometry_after:
            self.root.after_cancel(self.check_geometry_after)
            self.check_geometry_after = ""

    def on_frame_configure(self, event: Any = None) -> None:
        if event:
            dw = abs(event.width - self.last_width)
            dh = abs(event.height - self.last_height)

            if (dw < self.min_geometry_change) and (dh < self.min_geometry_change):
                return

            self.last_width = event.width
            self.last_height = event.height

        self.clear_geometry_after()

        self.check_geometry_after = self.root.after(
            self.geometry_delay, lambda: self.on_geometry_change()
        )

    def setup_images(self) -> None:
        from .args import args

        if args.icon:
            icon = Path(args.icon)
        else:
            icon = Path(self.here, "icon.png")

        try:
            self.root.iconphoto(False, tk.PhotoImage(file=icon))
        except BaseException as e:
            utils.error(e)

        self.image_path = Path(self.here, "image.jpg")
        self.portrait_path = Path(self.here, "portrait.jpg")

    def build_intro(self) -> None:
        from .args import args

        title = self.manifest["title"]
        uselinks = args.uselinks

        if not uselinks:
            uselinks = [
                app.lang("uselink_1"),
                app.lang("uselink_2"),
                app.lang("uselink_3"),
            ]

        self.intro = [
            f"{app.lang('intro_welcome')} {title}.",
            app.lang("intro_write"),
            " - ".join(self.commandlinks(["about", "help", "portrait"])),
        ]

        self.uselinks = [utils.make_promptlink(prompt) for prompt in uselinks]

    def commandlinks(self, names: list[str]) -> list[str]:
        """Make clickable links for commands, using the configured command prefix."""
        from .args import args

        return [
            utils.make_commandlink(f"{args.command_prefix}{name}") for name in names
        ]

    def setup(self, time_started: float) -> None:

        self.time_started = time_started
        self.check_commandoc()
        self.check_compact()
        self.check_sticky()

    def sigint_handler(self, sig: Any, frame: Any) -> None:
        self.exit(force=True)

    def run(self) -> None:
        from .args import args

        if not args.console:
            signal.signal(signal.SIGINT, self.sigint_handler)

        self.autorun()
        self.start_checks()
        self.root.mainloop()

    def exit(self, seconds: int | None = None, force: bool = False) -> None:
        from .args import args
        from .display import display
        from .dialogs import Dialog

        if args.no_exit and (not force):
            return

        if args.confirm_exit and (not force):

            def action() -> None:
                self.exit(seconds, force=True)

            Dialog.show_confirm(app.lang("exit_program"), action)
            return

        self.cancel_exit()
        d = (seconds * 1000) if seconds else self.exit_delay
        d = d if d >= self.exit_delay else self.exit_delay

        if not args.quiet:
            if seconds and seconds >= 1:
                secs = int(d / 1000)

                word = utils.singular_or_plural(
                    secs, app.lang("time_second"), app.lang("time_seconds")
                )

                display.print(f"Exiting in {secs} {word}.")

        self.exit_after = self.root.after(d, lambda: self.do_exit())

    def do_exit(self) -> None:
        from .console import console

        if console.session:
            # This fails when the console prompt is not running (it ended,
            # or is between prompts), and the exit must still happen then.
            try:
                console.session.app.exit(
                    exception=KeyboardInterrupt, style="class:aborting"
                )

                return
            except Exception as e:
                utils.error(e)

        self.destroy()

    def destroy(self) -> None:
        self.running = False
        self.root.destroy()

    def cancel_exit(self, feedback: bool = False) -> None:
        from .args import args
        from .display import display

        if args.quiet:
            feedback = False

        if self.exit_after:
            self.root.after_cancel(self.exit_after)
            self.exit_after = ""

            if feedback:
                display.print("Exit cancelled.")

    def exists(self) -> bool:
        if not hasattr(self, "root"):
            return False

        if not self.running:
            return False

        try:
            return bool(self.root.winfo_exists())
        except RuntimeError:
            return False
        except tk.TclError:
            return False

    def show_about(self) -> None:
        from .dialogs import Dialog, Commands

        title = self.manifest["title"]
        version = self.manifest["version"]
        author = self.manifest["author"]

        name = f"{title} v{version}"
        credit = f"{app.lang('about_developed')} {author}"
        cmds = Commands()
        cmds.add(app.lang("cmd_show_help"), lambda a: self.show_help("overview"))
        cmds.add(app.lang("cmd_ok"), lambda a: None)
        Dialog.show_dialog(name, cmds, image=self.image_path, subtitle=credit)

    def toggle_maximize(self) -> None:
        if self.root.attributes("-zoomed"):
            self.unmaximize()
        else:
            self.maximize()

    def maximize(self, update: bool = True) -> None:
        self.root.attributes("-zoomed", True)

        if update:
            self.update_bottom()

    def unmaximize(self, update: bool = True) -> None:
        self.root.attributes("-zoomed", False)

        if update:
            self.update_bottom()

    def on_geometry_change(self) -> None:
        from .display import display
        from .scrollers import scrollers
        from .dialogs import Dialog

        self.clear_geometry_after()
        scrollers.check_all_buttons()
        Dialog.check_all_buttons()
        display.refresh_format()

    def set_geometry(self) -> None:
        from .args import args

        width = args.width if args.width > 0 else self.theme.width
        height = args.height if args.height > 0 else self.theme.height
        self.root.geometry(f"{width}x{height}")

        if args.maximize:
            app.update()
            self.maximize(False)

    def update(self) -> None:
        self.root.update_idletasks()

    def update_bottom(self) -> None:
        from .display import display

        display.to_bottom()

        def action() -> None:
            self.update()
            display.to_bottom()

        self.root.after(100, lambda: action())

    def resize(self, dims: str | None = None) -> None:
        if dims:
            dims = dims.replace(" ", "")
            self.root.geometry(dims)
            return

        self.unmaximize(False)
        self.set_geometry()
        self.update_bottom()

    def toggle_compact(self) -> None:
        from .display import display

        if self.compact_enabled:
            self.disable_compact()
        else:
            self.enable_compact()

        display.update_scroll()

    def frame_enabled(self, name: str) -> bool:
        return bool(getattr(self, f"{name}_frame_enabled"))

    def hide_frame_cmd(self, name: str) -> None:
        from .display import display

        self.hide_frame(name)
        display.update_scroll()

    def hide_frame(self, name: str) -> None:
        from .widgets import widgets

        widget = getattr(widgets, f"{name}_frame")

        if not isinstance(widget, tk.Frame):
            return

        widget.grid_remove()
        setattr(self, f"{name}_frame_enabled", False)

    def show_frame_cmd(self, name: str) -> None:
        from .display import display

        self.show_frame(name)
        display.update_scroll()

    def show_frame(self, name: str) -> None:
        from .widgets import widgets

        widget = getattr(widgets, f"{name}_frame")

        if not isinstance(widget, tk.Frame):
            return

        widget.grid()
        setattr(self, f"{name}_frame_enabled", True)

    def toggle_frame(self, name: str) -> None:
        if not hasattr(self, f"{name}_frame_enabled"):
            return

        if self.frame_enabled(name):
            self.hide_frame(name)
        else:
            self.show_frame(name)

    def enable_compact(self) -> None:
        from .args import args

        confs = [
            args.compact_top,
            args.compact_details_1,
            args.compact_details_2,
            args.compact_input,
        ]

        custom = any(confs)

        if custom:
            if args.compact_top:
                self.hide_frame("top")

            if args.compact_details_1:
                self.hide_frame("details_1")

            if args.compact_details_2:
                self.hide_frame("details_2")

            if args.compact_input:
                self.hide_frame("input")
        else:
            self.hide_frame("details_1")
            self.hide_frame("details_2")

        self.after_compact(True)

    def disable_compact(self) -> None:
        self.show_frame("top")
        self.show_frame("details_1")
        self.show_frame("details_2")
        self.show_frame("input")
        self.after_compact(False)

    def after_compact(self, enabled: bool) -> None:
        from .display import display

        self.update()
        self.compact_enabled = enabled
        display.update_scroll()

    def check_compact(self) -> None:
        from .args import args

        if args.compact or args.display_mode:
            self.enable_compact()
        else:
            self.disable_compact()

    def get_system(self) -> str:
        return platform.system().lower()

    def clean_key_env(self, env: dict[str, str]) -> None:
        """Put the API key variables back to what the app was started with.
        The keys saved in the app must not reach the programs and scripts it launches.
        """
        for name, value in self.key_env.items():
            if value is None:
                env.pop(name, None)
            else:
                env[name] = value

    def get_env(self) -> dict[str, str]:
        env = os.environ.copy()
        self.clean_key_env(env)

        if getattr(sys, "frozen", False):
            lp_orig = env.get("LD_LIBRARY_PATH_ORIG")

            if lp_orig is not None:
                env["LD_LIBRARY_PATH"] = lp_orig
            else:
                env.pop("LD_LIBRARY_PATH", None)
        elif "APPIMAGE" in env:
            env.pop("LD_LIBRARY_PATH", None)

        return env

    def get_opener(self) -> str:
        system = self.get_system()
        opener = ""

        if system == "darwin":
            opener = "open"
        elif system == "windows":
            opener = "start"
        else:
            opener = "xdg-open"

        return opener

    def run_command(self, cmd: list[str], stdin: str | None = None) -> None:
        pipe = subprocess.PIPE if stdin is not None else None

        try:
            proc = subprocess.Popen(
                cmd,
                stdin=pipe,
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.STDOUT,
                text=True,
                env=self.get_env(),
            )

            if proc.stdin and stdin is not None:
                proc.stdin.write(stdin)
                proc.stdin.close()
        except BaseException as e:
            utils.error(e)

    def run_in_terminal(self, cmd: str) -> None:
        """Run a shell command in a new terminal window that stays open when it ends."""
        user_shell = utils.get_shell()

        # The command runs in the user's shell, but the pause is plain sh:
        # "read -p" only works in bash (zsh fails on it and closes at once).
        pause = "echo; printf 'Press Enter to close...'; read _"
        wrapped = f"{user_shell} -c {shlex.quote(cmd)}; {pause}"
        term_cmd = utils.get_terminal()

        if term_cmd in ["gnome-terminal", "kitty"]:
            self.run_command([term_cmd, "--", "sh", "-c", wrapped])
        else:
            self.run_command([term_cmd, "-e", "sh", "-c", wrapped])

    def exec(self, cmd: str, text: str = "", timeout: int = 0) -> tuple[str, int]:
        args = cmd.split(" ")

        proc = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stdin=subprocess.PIPE,
            shell=False,
            text=True,
            env=self.get_env(),
        )

        try:
            if timeout > 0:
                stdout, _ = proc.communicate(text, timeout=timeout)
            else:
                stdout, _ = proc.communicate(text)
        except Exception:
            return "", 1

        return stdout, proc.returncode

    def file_command(self, cmd: str, text: str) -> None:
        from .files import files

        tmpdir = tempfile.gettempdir()
        name = f"{self.temp_file_name()}.txt"
        path = Path(tmpdir, name)
        files.write_private(path, text, nofollow=True)
        self.run_command([cmd, str(path)])

    def run_program(self, cmd: str, text: str) -> None:
        items = cmd.split(" ")
        items = list(filter(None, items))
        items.append(text)
        app.run_command(items)

    def run_text_program(self, cmd: str, text: str) -> None:
        items = cmd.split(" ")
        items = list(filter(None, items))
        has_placeholder = False

        for index, item in enumerate(items):
            if "{text}" in item:  # ruff: ignore[missing-f-string-syntax]
                items[index] = item.replace("{text}", text)
                has_placeholder = True

        if not has_placeholder:
            if "-i" in items or "--stdin" in items:
                app.run_command(items, stdin=text)
                return

            items.append(text)

        app.run_command(items)

    def open_url(self, url: str) -> None:
        from .args import args

        url = utils.fix_url(url)
        self.open_generic(url, args.browser)

    def open_generic(self, arg: str, opener: str | None = None) -> None:
        if not arg:
            return

        if arg.startswith("~/"):
            arg = str(Path(arg).expanduser())

        # The argument can come from a link written by the model, it must
        # never be read as an option by the program that opens it.
        if arg.startswith("-"):
            arg = f"./{arg}"

        if opener:
            cmd = [opener, arg]
        else:
            cmd = [self.get_opener(), arg]

        self.run_command(cmd)

    def search_text(self, text: str) -> None:
        base_url = "https://www.google.com/search?"
        query_params = {"q": text}
        url = base_url + urllib.parse.urlencode(query_params)
        self.open_url(url)

    def setup_focus(self) -> None:
        self.root.bind("<FocusIn>", lambda e: self.on_focus_in(e))
        self.root.bind("<FocusOut>", lambda e: self.on_focus_out(e))

    def on_focus_in(self, event: Any) -> None:
        from .dialogs import Dialog
        from .menus import Menu

        what = str(event.widget)

        if what == ".":
            Dialog.focus_all()
            Menu.focus_all()

    def on_focus_out(self, event: Any) -> None:
        from .keyboard import keyboard

        what = str(event.widget)

        if what == ".":
            keyboard.reset()

    def set_title(self, extra: str = "") -> None:
        from .args import args
        from .config import config
        from .tasks import Tasks
        from .modelcontrol import modelcontrol

        title = args.title

        if not title:
            title = self.manifest["title"]

            if args.profile:
                title += f" ({args.profile})"

        if config.models:
            model_name = modelcontrol.replace_llama_text(config.models[0])
            title += f" - {model_name}"

        if Tasks.enabled.is_set() and Tasks.items:
            title += " - Tasks Running"

        if extra:
            title += f" - {extra}"

        self.root.title(title)

    def prepare(self) -> None:
        from .args import args
        from .paths import paths

        self.build_intro()

        if args.drag_and_drop:
            self.root = TkinterDnD.Tk(className=self.manifest["program"])
        else:
            self.root = tk.Tk(className=self.manifest["program"])

        if not args.quiet:
            m_title = self.manifest["title"]
            m_version = self.manifest["version"]
            utils.msg(f"{m_title}: {m_version} ({args.profile})")
            utils.msg(f"Config: {paths.config_dir}")
            utils.msg(f"Data: {paths.data_dir}")

        self.set_title()
        self.main_frame = tk.Frame(self.root, cursor="arrow")
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        self.root.minsize(100, 100)
        self.setup_images()
        self.setup_focus()
        self.setup_binds()
        self.main_frame.bind("<Configure>", lambda e: self.on_frame_configure(e))
        self.set_theme()
        self.set_geometry()
        self.show_window()

    def show_window(self) -> None:
        from .args import args

        padx = args.border_size
        pady = args.border_size
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=padx, pady=pady)

    def get_themes(self) -> dict[str, type[Theme]]:
        themes_dict = {}

        for module_info in sorted(
            pkgutil.iter_modules(themes_pkg.__path__), key=lambda x: x.name
        ):
            module_name = module_info.name

            if not module_name.endswith("_theme"):
                continue

            theme_name = module_name[:-6]

            class_name = (
                "".join(part.capitalize() for part in theme_name.split("_")) + "Theme"
            )

            module = importlib.import_module(
                f".themes.{module_name}", package=__package__
            )

            themes_dict[theme_name] = getattr(module, class_name)

        return themes_dict

    def resolve_theme_name(self, name: str) -> str:
        aliases = {
            "dark": "blue",
            "gray": "grey",
        }

        return aliases.get(name, name)

    def set_theme(self) -> None:
        from .args import args
        from .config import config

        if args.theme:
            config.set_value("theme", args.theme)

        themes = self.get_themes()
        theme_name = self.resolve_theme_name(config.theme)
        theme_class = themes.get(theme_name, themes[self.default_theme])
        self.theme = theme_class()
        self.theme.setup()

    def set_language(self) -> None:
        import importlib
        from .langs.english import LanguageEnglish

        language = self.arguments.args.language

        if not language:
            language = "english"

        class_name = f"Language{language.capitalize()}"
        self.english = LanguageEnglish()

        try:
            module = importlib.import_module(f".langs.{language}", package=__package__)
            language_class = getattr(module, class_name)
            self.language = language_class()
            self.language_str = language
        except (ImportError, AttributeError):
            self.language = LanguageEnglish()
            self.language_str = "english"

    def lang(self, text: str) -> str:
        value = getattr(self.language, text, "")

        if not value:
            value = getattr(self.english, text, "???")

        return value

    def apply_theme(self) -> None:
        from .args import args
        from .widgets import widgets
        from .display import display
        from .inputcontrol import inputcontrol

        self.set_theme()
        abc = args.border_color
        bc = abc if abc else self.theme.background_color
        self.root.configure(background=bc)
        self.main_frame.configure(background=self.theme.background_color)
        self.root.option_add("*background", self.theme.fallback_background)

        def walk(w: Any) -> None:
            if hasattr(w, "update_theme") and callable(w.update_theme):
                w.update_theme()
                return

            # Apply some generic updates if safe
            wclass = w.winfo_class()

            if wclass == "Label" and not hasattr(w, "is_custom_label"):
                try:
                    w.configure(
                        {
                            "background": self.theme.background_color,
                            "foreground": self.theme.foreground_color,
                        }
                    )
                except Exception:
                    pass

            for child in w.winfo_children():
                walk(child)

        walk(self.root)

        # Explicit calls for global controllers if needed
        if hasattr(display, "update_theme"):

            display.update_theme()
        if hasattr(widgets, "update_theme"):

            widgets.update_theme()
        if hasattr(inputcontrol, "update_theme"):
            inputcontrol.update_theme()

        from .dialogs import Dialog

        if hasattr(Dialog, "update_all_themes"):
            Dialog.update_all_themes()

    def setup_binds(self) -> None:
        self.main_frame.bind("<Button-1>", lambda e: self.on_frame_click())

    def on_frame_click(self) -> None:
        self.hide_all()

    def toggle_fullscreen(self) -> None:
        if self.root.attributes("-fullscreen"):
            self.unfullscreen()
        else:
            self.fullscreen()

    def fullscreen(self) -> None:
        self.root.attributes("-fullscreen", True)

    def unfullscreen(self) -> None:
        self.root.attributes("-fullscreen", False)

    def show_help(self, what: str, filter_text: str | None = None) -> None:
        from .display import display
        from .commands import commands
        from .keyboard import keyboard
        from .args import args
        from .scripts import scripts

        if what == "overview":
            version = self.manifest["version"]
            website = self.manifest["website"]
            readme = self.manifest["readme"]
            email = self.manifest["email"]
            see = self.commandlinks(["commands", "arguments", "keyboard", "scripts"])

            help_message = (
                f"{self.manifest['title']} v{version}\n"
                "This is an LLM Harness and Platform.\n"
                f"Website: {website}\n"
                f"Readme: {readme}\n"
                f"See: {see[0]}, {see[1]}, {see[2]}, and {see[3]}.\n"
                f"For support, contact {email}"
            )

            display.print(
                help_message,
                do_format=True,
            )

            return

        if what == "commands":
            tab_id = display.make_tab("Commands", mode="ignore")

            if not tab_id:
                return

            commands.show_help(tab_id, filter_text)
        elif what == "arguments":
            tab_id = display.make_tab("Arguments", mode="ignore")

            if not tab_id:
                return

            args.show_help(tab_id, filter_text)
        elif what == "keyboard":
            tab_id = display.make_tab("Keyboard", mode="ignore")

            if not tab_id:
                return

            keyboard.show_help(tab_id, filter_text)
        elif what == "scripts":
            tab_id = display.make_tab("Scripts", mode="ignore")

            if not tab_id:
                return

            scripts.show_help(tab_id, filter_text)
        else:
            return

        display.to_top(tab_id=tab_id)

    def hide_all(self, hide_dialog: bool = True, hide_menu: bool = True) -> None:
        from .dialogs import Dialog
        from .menus import Menu
        from .tooltips import ToolTip

        if hide_dialog:
            Dialog.hide_all()

        if hide_menu:
            Menu.hide_all()

        ToolTip.hide_all()

    def autorun(self) -> None:
        from .args import args
        from .commands import commands

        if not args.autorun:
            return

        def action() -> None:
            commands.exec(args.autorun)

        self.root.after(self.autorun_delay, lambda: action())

    def count(self) -> None:
        from .display import display
        from .session import session
        from .dialogs import Dialog

        texts = []
        num_tabs = len(display.book.pages)
        num_convs = session.count()
        texts.append(f"{app.lang('tabs')}: {num_tabs}")
        texts.append(f"{app.lang('items')}: {num_convs}")
        Dialog.show_message("\n".join(texts))

    def stats(self) -> None:
        from .args import args
        from .commands import commands
        from .keyboard import keyboard
        from .dialogs import Dialog

        lines = []
        lines.append(f"{app.lang('cmd_commands')}: {len(commands.commands)}")
        lines.append(f"{app.lang('cmd_arguments')}: {len(vars(args))}")
        lines.append(f"{app.lang('cmd_keyboard')}: {len(keyboard.commands)}")

        Dialog.show_message("\n".join(lines))

    def show_memory(self) -> None:
        from .dialogs import Dialog

        process = psutil.Process(os.getpid())
        memory_in_bytes = process.memory_info().rss
        memory_in_megabytes = int(memory_in_bytes / (1024 * 1024))
        Dialog.show_message(f"{app.lang('info_memory')}: {memory_in_megabytes} MB")

    def show_started(self) -> None:
        from .dialogs import Dialog

        date = utils.to_date(self.time_started)
        date += "\n"
        date += utils.time_ago(self.time_started, utils.now())
        Dialog.show_message(date)

    def show_date(self) -> None:
        from .dialogs import Dialog

        text = utils.to_date(utils.now())
        Dialog.show_message(text)

    def toggle_sticky(self) -> None:
        if self.sticky:
            self.disable_sticky()
        else:
            self.enable_sticky()

    def enable_sticky(self) -> None:
        self.sticky = True
        self.root.attributes("-topmost", True)

    def disable_sticky(self) -> None:
        self.sticky = False
        self.root.attributes("-topmost", False)

    def check_sticky(self) -> None:
        from .args import args

        if args.sticky:
            self.enable_sticky()

    def check_commandoc(self) -> None:
        from .args import args
        from .commands import commands
        from .scripts import scripts

        exit = False

        if args.commandoc:
            commands.run("commandoc", args.commandoc)
            exit = True

        if args.argumentdoc:
            commands.run("argumentdoc", args.argumentdoc)
            exit = True

        if args.keyboardoc:
            commands.run("keyboardoc", args.keyboardoc)
            exit = True

        if args.scriptdoc:
            scripts.make_scriptdoc(args.scriptdoc)
            exit = True

        if exit:
            sys.exit(0)

    def on_stream_ended(self, tab_id: str) -> None:
        from .commands import commands
        from .scripts import MeltdownAPI

        commands.after_stream()
        self.check_response_file()
        self.check_response_program()

        if tab_id in MeltdownAPI.waiting_events:
            MeltdownAPI.waiting_events[tab_id].set()

    def do_checks(self) -> None:
        from .args import args
        from .models import models
        from .widgets import widgets
        from .display import display
        from .scripts import scripts

        is_current_streaming = display.current_tab in models.streaming_tabs
        is_current_scripting = display.current_tab in scripts.running_scripts
        is_busy = is_current_streaming or is_current_scripting

        if is_busy:
            if not self.streaming:
                self.streaming = True
                self.stop_requested = False
                widgets.enable_stop_button()
            elif is_current_scripting or not self.stop_requested:
                widgets.enable_stop_button()
        elif self.streaming:
            self.streaming = False
            self.stop_requested = False
            widgets.disable_stop_button()

        if args.disable_buttons:
            if display.num_tabs_open <= 1:
                if self.close_enabled:
                    self.close_enabled = False
                    widgets.disable_close_button()
            elif not self.close_enabled:
                self.close_enabled = True
                widgets.enable_close_button()

    def on_stop_requested(self) -> None:
        from .widgets import widgets
        from .scripts import scripts
        from .display import display

        if self.stop_requested:
            return

        self.stop_requested = True

        if display.current_tab not in scripts.running_scripts:
            widgets.disable_stop_button()

    def start_checks(self) -> None:
        # Always reschedule, one failing check must not stop the loop for good
        try:
            self.do_checks()
        except Exception as e:
            utils.error(e)
        finally:
            app.root.after(self.checks_delay, self.start_checks)

    def focused(self) -> tk.Widget | None:
        if app.exists():
            widget = self.root.focus_get()

            if isinstance(widget, tk.Widget):
                return widget

        return None

    def open_profile(self) -> None:
        from .args import args
        from .paths import paths
        from .dialogs import Dialog, Commands

        cmds = Commands()

        def show_config() -> None:
            self.open_generic(str(paths.config_dir))

        def show_data() -> None:
            self.open_generic(str(paths.data_dir))

        cmds.add(app.lang("cmd_config"), lambda a: show_config())
        cmds.add(app.lang("cmd_data"), lambda a: show_data())
        Dialog.show_dialog(f"{app.lang('profile')}: {args.profile}", cmds)

    def show_info(self) -> None:
        from .dialogs import Dialog, Commands
        from .display import display

        cmds = Commands()
        cmds.add(app.lang("info_portrait"), lambda a: self.show_portrait())
        cmds.add(app.lang("info_count"), lambda a: app.count())
        cmds.add(app.lang("info_stats"), lambda a: app.stats())
        cmds.add(app.lang("info_size"), lambda a: display.show_size())
        cmds.add(app.lang("info_date"), lambda a: self.show_date())
        cmds.add(app.lang("info_started"), lambda a: self.show_started())
        cmds.add(app.lang("info_memory"), lambda a: self.show_memory())
        Dialog.show_dialog(app.lang("title_information"), cmds)

    def get_name(self) -> str:
        from .config import config

        return config.name_ai if config.name_ai else "Your Friend"

    def download_image(self, url: str) -> Path | None:
        if not hasattr(self, "remote_images"):
            self.remote_images: dict[str, Path] = {}

        if url in self.remote_images:
            cached_path = self.remote_images[url]

            if cached_path.exists():
                return cached_path

        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

            with urllib.request.urlopen(req, timeout=5) as response:
                data = response.read()

            # Take the extension from the URL path only, the old split on the
            # whole URL produced things like "com/" and the save then failed.
            suffix = Path(urllib.parse.urlparse(url).path).suffix.lstrip(".")
            ext = suffix[:4] if suffix.isalnum() else "jpg"
            name = f"mlt_img_{utils.now_int()}_{utils.random_word()}.{ext}"
            tmp = Path(tempfile.gettempdir(), name)

            with Path(tmp).open("wb") as f:
                f.write(data)

            self.remote_images[url] = tmp
            return tmp
        except Exception:
            return None

    def show_portrait(self, name: str = "") -> None:
        from .args import args
        from .config import config
        from .dialogs import Dialog, Commands
        from .characters import characters

        name = name or config.name_ai
        image_path: Path | str | None = characters.get_portrait(name)

        if not image_path:
            if args.portrait:
                image_path = args.portrait
            else:
                image_path = self.portrait_path

        if isinstance(image_path, str):
            if image_path.startswith(("http://", "https://")):
                image_path = self.download_image(image_path)
            else:
                image_path = Path(image_path)

        if (not image_path) or (not image_path.exists()):
            return

        cmds = Commands()
        cmds.add(app.lang("cmd_describe"), lambda a: self.describe())
        cmds.add(app.lang("cmd_ok"), lambda a: None)

        Dialog.show_dialog(
            self.get_name(),
            image=image_path,
            image_width=350,
            commands=cmds,
            id_="portrait_dialog",
        )

    def hide_portrait(self) -> None:
        from .dialogs import Dialog

        dialog = Dialog.get_by_id("portrait_dialog")

        if dialog:
            dialog.hide()

    def show_corner_image(self, image_path: Path | str | None = None) -> None:
        if not image_path:
            return

        if isinstance(image_path, str):
            if image_path.startswith(("http://", "https://")):
                image_path = self.download_image(image_path)
            else:
                image_path = Path(image_path)

        if (not image_path) or (not image_path.exists()):
            return

        try:
            img = Image.open(image_path)
            img.thumbnail((350, 350), Image.Resampling.LANCZOS)
            tk_img = ImageTk.PhotoImage(img)
        except Exception:
            return

        if (
            not hasattr(self, "corner_image_label")
            or not self.corner_image_label.winfo_exists()
        ):
            self.corner_image_label = tk.Label(
                self.root,
                bg=self.theme.background_color,
                borderwidth=0,
                highlightthickness=0,
            )

        self.corner_image_label.configure(image=tk_img)
        self.corner_image_label.image = tk_img  # type: ignore

        # Place it at the top right of the application window (inside the root)
        # Using place allows it to float over the existing grid/pack layout
        self.corner_image_label.place(relx=1.0, rely=0.0, x=0, y=0, anchor="ne")
        self.corner_image_label.lift()

    def hide_corner_image(self) -> None:
        if (
            hasattr(self, "corner_image_label")
            and self.corner_image_label.winfo_exists()
        ):
            self.corner_image_label.place_forget()

    def describe(self) -> None:
        from .display import display
        from .models import models

        tab_id = display.current_tab

        if not display.tab_is_empty(tab_id):
            tab_id = display.make_tab()

        name = self.get_name()
        text = f"Hello {name}. Please describe yourself."
        models.prompt(text, tab_id)

    def check_response_file(self) -> None:
        from .args import args
        from .models import models
        from .files import files

        if not args.response_file:
            return

        path = Path(args.response_file)
        path.touch(exist_ok=True)

        if not path.exists():
            return

        text = models.last_response

        if not text:
            return

        files.write(path, text)

    def check_response_program(self) -> None:
        from .args import args
        from .models import models

        if not args.response_program:
            return

        text = models.last_response

        if not text:
            return

        self.run_program(args.response_program, text)

    def pick_theme(self, name: str = "") -> None:
        from .config import config
        from .dialogs import Dialog, Commands

        themes = self.get_themes()

        def action(name: str) -> None:
            config.set("theme", name)
            self.apply_theme()

        theme_name = self.resolve_theme_name(name)

        if theme_name in themes:
            action(theme_name)
            return

        cmds = Commands()

        for theme in themes:
            label = app.lang(f"color_{theme}")

            if label == "???":
                label = theme.replace("_", " ").title()

            cmds.add(
                label,
                lambda arg, theme=theme: action(theme),
                no_hide=True,
            )

        Dialog.show_dialog(app.lang("title_color_theme"), cmds)

    def border_effect_on(self) -> None:
        from .args import args

        if args.border_effect:
            if args.border_effect_color:
                color = args.border_effect_color
            else:
                color = self.theme.button_active_background

            self.root.configure(background=color)

    def border_effect_off(self) -> None:
        from .args import args

        if args.border_effect:
            abc = args.border_color
            bc = abc if abc else self.theme.background_color
            self.root.configure(background=bc)

    def notify(self, text: str) -> None:
        from .args import args

        d = args.notify_duration

        # No shell here: the text can come from model output or scripts,
        # and quoting it into a command line would allow running anything.
        self.run_command(["notify-send", "Meltdown 🫠", str(text), "-t", str(d)])

    def save_temp_file(self, text: str, extension: str = "txt") -> Path:
        from .files import files

        ext = extension.strip(".")

        if not ext:
            ext = "txt"

        tmpdir = tempfile.gettempdir()
        name = f"{self.temp_file_name()}.{ext}"
        path = Path(tmpdir, name)
        files.write_private(path, text, nofollow=True)
        return path

    def save_stash_file(self, text: str, extension: str = "txt") -> Path:
        from .files import files
        from .paths import paths

        ext = extension.strip(".")

        if not ext:
            ext = "txt"

        name = f"{self.temp_file_name()}.{ext}"
        path = Path(paths.stash, name)
        files.write(path, text)
        return path

    def temp_file_name(self, tag: str = "file") -> str:
        date = utils.now_int()
        word = utils.random_word()
        return f"mlt_{tag}_{date}_{word}"

    def update_input(self) -> None:
        from .inputcontrol import inputcontrol
        from .filecontrol import filecontrol

        if inputcontrol.input.get():
            inputcontrol.write_button.set_font(self.theme.font("button_highlight"))  # type: ignore
        else:
            inputcontrol.write_button.set_font(self.theme.font("button"))  # type: ignore

        if filecontrol.get():
            inputcontrol.files_button.set_font(self.theme.font("button_highlight"))  # type: ignore
        else:
            inputcontrol.files_button.set_font(self.theme.font("button"))  # type: ignore

    def file_dialog(
        self,
        title: str,
        initial_dir: str | Path | None,
        mode: str = "open",
        multiple: bool = False,
    ) -> Any:
        env = self.get_env()

        if platform.system() not in ("Windows", "Darwin"):
            if shutil.which("kdialog"):
                cmd = ["kdialog", "--title", title]

                if mode == "save":
                    cmd.append("--getsavefilename")
                else:
                    cmd.append("--getopenfilename")

                cmd.append(str(initial_dir) if initial_dir else ".")

                if multiple:
                    cmd.extend(["--multiple", "--separate-output"])

                try:
                    result = subprocess.run(
                        cmd, capture_output=True, text=True, check=False, env=env
                    )

                    if result.returncode == 0:
                        if multiple:
                            files = result.stdout.strip().split("\n")
                            return [f for f in files if f]

                        return result.stdout.strip()

                    if result.returncode == 1:
                        return [] if multiple else ""
                except BaseException as e:
                    utils.error(e)
            elif shutil.which("zenity"):
                cmd = ["zenity", "--file-selection", "--title", title]

                if mode == "save":
                    cmd.extend(["--save", "--confirm-overwrite"])

                if multiple:
                    cmd.extend(["--multiple", "--separator=\n"])

                if initial_dir:
                    cmd.append(f"--filename={initial_dir}/")

                try:
                    result = subprocess.run(
                        cmd, capture_output=True, text=True, check=False, env=env
                    )

                    if result.returncode == 0:
                        if multiple:
                            files = result.stdout.strip().split("\n")
                            return [f for f in files if f]

                        return result.stdout.strip()

                    if result.returncode == 1:
                        return [] if multiple else ""
                except BaseException as e:
                    utils.error(e)

        if mode == "save":
            res = filedialog.asksaveasfilename(title=title, initialdir=initial_dir)
            return res or ""

        if multiple:
            res_lst = filedialog.askopenfilenames(title=title, initialdir=initial_dir)
            return list(res_lst) if res_lst else []

        res = filedialog.askopenfilename(title=title, initialdir=initial_dir)
        return res or ""

    def file_dialog_single(
        self,
        title: str,
        initial_dir: str | Path | None,
        mode: str = "open",
    ) -> str:
        return str(self.file_dialog(title, initial_dir, mode=mode, multiple=False))

    def file_dialog_multi(
        self,
        title: str,
        initial_dir: str | Path | None,
    ) -> list[str]:
        return list(self.file_dialog(title, initial_dir, mode="open", multiple=True))

    def pick_file(self, title: str = "", initial_dir: str | Path | None = None) -> str:
        if not title:
            title = app.lang("select_file")

        return self.file_dialog_single(title, initial_dir, mode="open")

    def pick_files(
        self, title: str = "", initial_dir: str | Path | None = None
    ) -> list[str]:
        if not title:
            title = app.lang("select_files")

        return self.file_dialog_multi(title, initial_dir)

    def save_file(self, title: str = "", initial_dir: str | Path | None = None) -> str:
        if not title:
            title = app.lang("save_file")

        return self.file_dialog_single(title, initial_dir, mode="save")


app = App()
