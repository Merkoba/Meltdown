from __future__ import annotations

# Standard
import json
import random
from typing import Any
from collections.abc import Callable
from pathlib import Path

# Modules
from .app import app
from .utils import utils
from .memory import memory
from .shared import shared


class Config:
    def __init__(self) -> None:
        self.save_after = ""
        self.model_changed_by_user = False

        self.default_system = app.lang("config_system")
        self.default_fragments = ""
        self.default_characters = ""
        self.default_parameters = ""
        self.default_avatar_user = "🥶"
        self.default_avatar_ai = "🫠"
        self.default_name_user = "Joe"
        self.default_name_ai = "Melt"
        self.default_max_tokens = 4096
        self.default_temperature = 1.0
        self.default_models: list[str] = []
        self.default_history = 3
        self.default_seed = -1
        self.default_font_size = 16
        self.default_font_size_input = 16
        self.default_font_size_write = 16
        self.default_font_family = "sans-serif"
        self.default_search_tool = "no"
        self.default_image_tool = "no"
        self.default_memory_tool = "no"
        self.default_document_tool = "no"
        self.default_clipboard_tool = "no"
        self.default_theme = "grey"

        self.system = "auto"
        self.fragments = ""
        self.characters = ""
        self.parameters = ""
        self.models = self.default_models
        self.name_user = self.default_name_user
        self.name_ai = self.default_name_ai
        self.max_tokens = self.default_max_tokens
        self.temperature = self.default_temperature
        self.history = self.default_history
        self.seed = self.default_seed
        self.font_size = self.default_font_size
        self.font_size_input = self.default_font_size_input
        self.font_size_write = self.default_font_size_write
        self.font_family = self.default_font_family
        self.search_tool = self.default_search_tool
        self.image_tool = self.default_image_tool
        self.memory_tool = self.default_memory_tool
        self.document_tool = self.default_document_tool
        self.clipboard_tool = self.default_clipboard_tool
        self.theme = self.default_theme
        self.avatar_user = self.default_avatar_user
        self.avatar_ai = self.default_avatar_ai

        self.locals = [
            "theme",
            "font_size",
            "font_family",
        ]

        self.clearables = [
            "system",
            "input",
            "name_user",
            "name_ai",
            "avatar_user",
            "avatar_ai",
            "fragments",
            "characters",
            "parameters",
        ]

        self.path_keys = [
            "models",
        ]

        self.auto_keys = [
            "system",
        ]

        self.tools = [
            "search_tool",
            "image_tool",
            "memory_tool",
            "document_tool",
            "clipboard_tool",
        ]

        self.validations: dict[str, Callable[..., Any]] = {
            "history": lambda x: max(0, x),
            "name_user": lambda x: self.get_default("name_user") if not x else x,
            "name_ai": lambda x: self.get_default("name_ai") if not x else x,
        }

    def defaults(self) -> dict[str, Any]:
        items: dict[str, Any] = {}

        for key in dir(self):
            if key.startswith("default_"):
                name = key.replace("default_", "")
                value = getattr(self, key)
                items[name] = value

        return items

    def get(self, key: str) -> Any:
        if hasattr(self, key):
            return getattr(self, key)

        return None

    def get_default(self, key: str) -> Any:
        name = f"default_{key}"

        if hasattr(self, name):
            return getattr(self, name)

        return None

    def exists(self, key: str) -> bool:
        return hasattr(self, key)

    def print_config(self) -> None:
        from .display import display

        display.print("Config:")
        text = []

        for key in sorted(self.defaults()):
            value = getattr(self, key)

            if value == "":
                value = "[Empty]"

            text.append(f"{key}: {value}")

        display.print("\n".join(text))

    def get_string(self) -> str:
        conf = {}

        for key in self.defaults():
            if key in self.locals:
                continue

            conf[key] = getattr(self, key)

        return json.dumps(conf)

    def load(self) -> None:
        from .args import args

        if args.config:
            self.load_arg()
        else:
            self.load_file()

    def save_state(self, name: str | None = None) -> None:
        from .paths import paths
        from .args import args
        from .files import files
        from .app import app

        if name == "last":
            self.save_last()
            return

        if not paths.configs.exists():
            paths.configs.mkdir(parents=True, exist_ok=True)

        if name:
            file_path = str(Path(paths.configs, f"{name}.json"))
        else:
            initial_dir = paths.configs
            file_path = app.save_file(app.lang("save_config"), initial_dir)

        if not file_path:
            return

        path = Path(file_path)
        conf = self.get_string()
        files.write(path, conf)
        memory.set_value("last_config", path.stem)

        if not args.quiet:
            utils.saved_path(path)

    def load_state(self, name: str | None = None) -> None:
        from .app import app
        from .args import args
        from .paths import paths
        from .display import display
        from .files import files

        if name == "last":
            self.load_last()
            return

        if not paths.configs.exists():
            paths.configs.mkdir(parents=True, exist_ok=True)

        if name:
            fname = files.full_name(name)
            path = Path(paths.configs, fname)
        else:
            initial_dir = paths.configs
            file_path = app.pick_file(app.lang("load_config"), initial_dir)

            if not file_path:
                return

            path = Path(file_path)

        if (not path.exists()) or (not path.is_file()):
            if not args.quiet:
                display.print(app.lang("config_not_found"))

            return

        self.apply(path)
        self.after_load()
        memory.set_value("last_config", path.stem)

        if not args.quiet:
            utils.loaded_path(path)

        app.set_title()

    def after_load(self) -> None:
        from .widgets import widgets

        widgets.fill()
        self.save()

    def apply(self, path: Path) -> None:
        from .args import args
        from .files import files

        try:
            conf = files.load(path)
        except BaseException:
            backup = files.backup_broken(path)

            if backup:
                utils.msg(f"Config could not be read, a copy was kept at {backup}")
            elif not args.quiet:
                utils.msg("Creating empty config.json")

            conf = {}

        if not isinstance(conf, dict):
            conf = {}

        for key, default in self.defaults().items():
            if key not in conf:
                continue

            value = conf[key]

            # A hand-edited or damaged file must not break the app later
            # with values of the wrong type, keep the current one instead.
            if not self.valid_type(value, default):
                utils.msg(f"Config: ignoring invalid value for '{key}'")
                continue

            setattr(self, key, value)

    def valid_type(self, value: Any, default: Any) -> bool:
        """Check that a loaded value matches the type of its default."""

        if isinstance(value, bool):
            return isinstance(default, bool)

        if isinstance(default, float):
            return isinstance(value, (int, float))

        # A list holding anything but text (the models) stopped the app
        # from starting at all.
        if isinstance(default, list):
            return isinstance(value, list) and all(isinstance(v, str) for v in value)

        if isinstance(default, (int, str)):
            return isinstance(value, type(default))

        return True

    def load_file(self) -> None:
        from .paths import paths

        if not paths.config.exists():
            paths.config.parent.mkdir(parents=True, exist_ok=True)
            paths.config.touch(exist_ok=True)

        self.apply(paths.config)

    def load_arg(self) -> None:
        from .args import args
        from .paths import paths

        try:
            name = args.config

            if not name.endswith(".json"):
                name += ".json"

            path = Path(name)

            if (not path.exists()) or (not path.is_file()):
                path = Path(paths.configs, name)

            if (not path.exists()) or (not path.is_file()):
                args.config = ""
                self.load_file()
                return

            self.apply(path)
            self.save()
        except BaseException as e:
            utils.error(e)
            args.config = ""
            self.load_file()

    def clear_save(self) -> None:
        from .app import app

        if self.save_after:
            app.root.after_cancel(self.save_after)
            self.save_after = ""

    def save(self) -> None:
        from .app import app

        if not app.exists():
            return

        self.clear_save()
        self.save_after = app.root.after(shared.save_delay, lambda: self.do_save())

    def flush(self) -> None:
        """Write a save that is still waiting, for when the app is closing."""
        if not self.save_after:
            return

        # The timer died with the window, there is nothing left to cancel
        self.save_after = ""

        self.do_save()

    def do_save(self) -> None:
        from .paths import paths
        from .files import files

        self.clear_save()
        conf = {}

        for key in self.defaults():
            conf[key] = getattr(self, key)

        files.save(paths.config, conf)

    def update(self, key: str) -> bool:
        from .widgets import widgets
        from .files import files
        from .combobux import ComboBux

        if not hasattr(self, key):
            return False

        widget = getattr(widgets, key)

        if widget:
            if isinstance(widget, ComboBux):
                value = widget.get_value()
            else:
                value = widget.get()

            if key in self.path_keys:
                value = files.clean_path(value)

            return self.set(key, value)

        return False

    def set_value(self, key: str, value: Any) -> None:
        if getattr(self, key) == value:
            return

        setattr(self, key, value)
        self.save()

    def set(
        self,
        key: str,
        value: Any,
        on_change: bool = True,
        prints: bool = False,
        by: str = "normal",
    ) -> bool:
        from .app import app
        from .widgets import widgets
        from .display import display
        from .inputcontrol import inputcontrol

        default = self.get_default(key)
        vtype = default.__class__

        if key in self.auto_keys:
            if value.strip() == default.strip():
                value = "auto"

        if vtype is str:
            value = str(value)
        elif vtype is int:
            try:
                value = int(value)
            except BaseException:
                widgets.fill_widget(key, default)

                if prints:
                    display.print("Invalid value.")

                return False
        elif vtype is float:
            try:
                value = float(value)
            except BaseException:
                widgets.fill_widget(key, default)

                if prints:
                    display.print("Invalid value.")

                return False
        elif vtype is bool:
            if utils.is_bool_true(value):
                value = True
            elif utils.is_bool_false(value):
                value = False
            else:
                return False

        if key in self.validations:
            value = self.validations[key](value)

        current = getattr(self, key)
        widgets.fill_widget(key, value)

        if current == value:
            if prints:
                display.print("Already set to that.")

            return False

        setattr(self, key, value)
        self.save()

        if on_change:
            if (key == "font_size") or (key == "font_family"):
                self.on_font_change(key)
            elif key == "font_size_input":
                inputcontrol.update_font()
            elif key == "font_size_write":
                inputcontrol.update_font_write()
            elif key == "models":
                app.set_title()
                inputcontrol.update_placeholder()
                self.model_changed_by_user = by == "user"
            elif key in ("name_user", "name_ai"):
                from .characters import characters

                avatar = characters.get_avatar(value)

                if avatar:
                    avatar_key = "avatar_user" if key == "name_user" else "avatar_ai"
                    self.set(avatar_key, avatar)

        return True

    def reset(self, force: bool = False) -> None:
        from .dialogs import Dialog

        keep = ("models",)

        def action() -> None:
            for key in self.defaults():
                if key in keep:
                    continue

                if key in self.locals:
                    continue

                default = self.get_default(key)

                if default is not None:
                    setattr(self, key, default)

            self.after_load()

        if force:
            action()
            return

        Dialog.show_confirm(app.lang("remove_configs"), action)

    def reset_one(self, key: str, focus: bool = True, on_change: bool = True) -> None:
        from .widgets import widgets

        if not hasattr(self, key):
            return

        default = self.get_default(key)

        # Always ensure the widget shows the default, even if config already equals it
        if getattr(self, key) != default:
            self.set(key, default, on_change=on_change)

        # Fill widget regardless so the UI reflects the default immediately
        widgets.fill_widget(key, default, focus=focus)

    def on_font_change(self, key: str) -> None:
        from .display import display

        display.update_font(key)

    def menu(self) -> None:
        from .dialogs import Dialog, Commands

        cmds = Commands()
        cmds.add(app.lang("cmd_open"), lambda a: self.open_directory())
        cmds.add(app.lang("cmd_load"), lambda a: self.load_state())
        cmds.add(app.lang("cmd_reset"), lambda a: self.reset())
        cmds.add(app.lang("cmd_save"), lambda a: self.save_state())
        Dialog.show_dialog(app.lang("title_config_menu"), commands=cmds)

    def set_command(self, cmd: str) -> None:
        from .display import display
        from .args import args
        from .dialogs import Dialog

        if not cmd:
            display.print("Format: [name] [value]")
            return

        name, value = utils.cmd_value(cmd)
        name = name.lower()

        if not name:
            return

        name = name.strip()

        if name not in self.defaults():
            display.print("Invalid config.")
            return

        # If no value provided, just display current value
        if not value:
            current_value = getattr(self, name)

            if current_value == "":
                current_value = "[Empty]"

            cv = str(current_value)

            if ("\n" in cv) or (len(cv) >= 100):
                Dialog.show_msgbox(f"Config: {name}", current_value)
            else:
                display.print(
                    f"Config: `{name}` is set to `{current_value}`", do_format=True
                )

            return

        value = value.strip()
        value = utils.empty_string(value)

        if value == "reset":
            self.reset_one(name, focus=False)
            value = ""
        elif not self.set(name, value, prints=True):
            return

        if not args.quiet:
            svalue = getattr(self, name)

            if svalue == "":
                svalue = "[Empty]"

            display.print(f"Config: `{name}` set to `{svalue}`", do_format=True)

    def command(self, cmd: str | None = None) -> None:
        if not cmd:
            self.menu()
            return

        self.set_command(cmd)

    def save_last(self) -> None:
        if not memory.last_config:
            return

        self.save_state(memory.last_config)

    def load_last(self) -> None:
        if not memory.last_config:
            return

        self.load_state(memory.last_config)

    def open_directory(self) -> None:
        from .app import app
        from .paths import paths

        paths.configs.mkdir(parents=True, exist_ok=True)
        app.open_generic(str(paths.configs))

    def randomize(self) -> None:
        temp = random.uniform(0.0, 1.0)
        temp = round(temp, 2)
        seed = random.randint(0, 10000)
        self.set("temperature", temp, prints=False)
        self.set("seed", seed, prints=False)

    def get_auto(self, key: str) -> Any:
        value = getattr(self, key)

        if value == "auto":
            return self.get_default(key)

        return value


config = Config()
