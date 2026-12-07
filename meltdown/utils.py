from __future__ import annotations

# Standard
import os
import re
import time
import shutil
import random
import string
import logging
import inspect
import tomllib
import tkinter as tk
import importlib.util
from logging.handlers import RotatingFileHandler
from difflib import SequenceMatcher
from typing import Any
from pathlib import Path
from datetime import datetime
from typing import TYPE_CHECKING
from collections.abc import Callable

# Libraries
import q as qlib  # type: ignore
from rich.console import Console

# Modules
from .shared import shared

if TYPE_CHECKING:
    from .menus import Menu


class Utils:
    def __init__(self) -> None:
        self.error_logger: logging.Logger | None = None
        self.console = Console()
        self.nouns: list[str] = []
        self.protocols = ("https://", "http://")
        self.dprint_texts: list[str] = []
        self.last_dprint = 0

    def get_linux_display(self) -> str:
        # XDG_SESSION_TYPE is a modern and reliable way to check.
        session_type = os.environ.get("XDG_SESSION_TYPE")

        if session_type == "wayland":
            return "wayland"
        if session_type == "x11":
            return "xorg"

        # WAYLAND_DISPLAY is another strong indicator for Wayland.
        if os.environ.get("WAYLAND_DISPLAY"):
            return "wayland"

        # If DISPLAY is set, it's very likely Xorg.
        if os.environ.get("DISPLAY"):
            return "xorg"

        # Default if nothing is found, as Xorg was the long-time default.
        return "xorg"

    def similarity(self, a: str, b: str) -> float:
        matcher = SequenceMatcher(None, a, b)
        return matcher.ratio()

    def check_match(self, a: str, b: str) -> bool:
        if a == b:
            return True

        return self.similarity(a, b) >= shared.similar_threshold

    def q(*args: Any) -> None:
        qlib.q(args)

    def most_similar(self, text: str, items: list[str]) -> str | None:
        best_match: str | None = None
        best_ratio = 0.0

        for item in items:
            ratio = self.similarity(text, item)

            if ratio >= shared.similar_threshold:
                if ratio > best_ratio:
                    best_ratio = ratio
                    best_match = item

        return best_match

    def tk_len(self, text: str) -> int:
        """Length of text measured in Tk text-widget index units."""

        # Tk 8.6 stores non-BMP chars (like emojis) as UTF-16 surrogate pairs,
        # so each one takes 2 index positions. Tk 9 counts code points instead.
        if tk.TclVersion >= 9.0:
            return len(text)

        return len(text.encode("utf-16-le")) // 2

    def tk_col_to_py(self, line: str, tk_col: int) -> int:
        """Convert a Tk column on a line into a Python string index."""
        py_col = 0
        curr_tk = 0

        for c in line:
            if curr_tk >= tk_col:
                break

            curr_tk += self.tk_len(c)
            py_col += 1

        return py_col

    def escape_regex(self, chars: str) -> str:
        escaped_chars = [re.escape(char) for char in chars]
        return "".join(escaped_chars)

    def msg(self, text: str) -> None:
        from .args import args

        if args.rich_console:
            self.console.print(text)
        else:
            print(text)  # ruff: ignore[print]

    def error(self, error: str | BaseException) -> None:
        from .args import args

        caller = inspect.stack()[1]
        fname = Path(caller[1]).name
        line = caller[2]
        name = caller[3]

        errmsg = f"{fname} | {name} | {line} | {error}"

        if args.log_errors:
            if not self.error_logger:
                self.create_error_logger()

            if self.error_logger:
                self.error_logger.error(errmsg)

        if args.errors:
            if args.rich_console:
                self.console.print_exception(show_locals=True)
            else:
                print(errmsg)  # ruff: ignore[print]

        self.q(error)

    def create_error_logger(self) -> None:
        from .paths import paths

        if not paths.errors.exists():
            paths.errors.mkdir(parents=True, exist_ok=True)

        file_path = Path(paths.errors, "error.log")
        self.error_logger = logging.getLogger(__name__)
        self.error_logger.setLevel(logging.ERROR)
        error_handler = RotatingFileHandler(file_path, maxBytes=2000, backupCount=5)
        error_handler.setLevel(logging.ERROR)
        self.error_logger.addHandler(error_handler)
        formatter = logging.Formatter("%(asctime)s - %(message)s")
        error_handler.setFormatter(formatter)

    def seconds_string(self, name: str, start: float, end: float) -> str:
        from .app import app

        num = round(start - end, 1)

        m = self.singular_or_plural(
            num, app.lang("time_second"), app.lang("time_seconds")
        )

        return f"{name}: {num} {m}"

    def check_time(self, name: str, last_time: float) -> tuple[str, float]:
        time_now = self.now()
        seconds_str = self.seconds_string(name, time_now, last_time)
        return seconds_str, time_now

    def now(self) -> float:
        return time.time()

    def now_int(self) -> int:
        return int(time.time())

    def date(self) -> str:
        time_now = datetime.now()
        return time_now.strftime("%Y-%m-%d %H:%M:%S")

    def get_time(self) -> str:
        time_now = datetime.now()
        return time_now.strftime("%I:%M:%S %p")

    def get_time_24(self) -> str:
        time_now = datetime.now()
        return time_now.strftime("%H:%M:%S")

    def to_date(self, timestamp: float, minimal: bool = False) -> str:
        dt_object = datetime.fromtimestamp(timestamp)
        hour = dt_object.strftime("%I").lstrip("0")

        if minimal:
            dstr = dt_object.strftime(f"{hour}:%M %p")
        else:
            dstr = dt_object.strftime(f"%b %d %Y - {hour}:%M %p")

        return dstr

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def today(self) -> str:
        def add_suffix(day: int) -> str:
            if 10 <= day % 100 <= 20:
                suffix = "th"
            else:
                suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
            return f"{day}{suffix}"

        current_time = datetime.now()
        suffix = add_suffix(current_time.day)
        return current_time.strftime("%A {0} of %B %Y").format(suffix)

    def copy(self, text: str, command: bool = False) -> None:
        from .args import args
        from .app import app

        if command and args.on_copy:
            app.file_command(args.on_copy, text)

        app.root.clipboard_clear()
        app.root.clipboard_append(text)
        app.root.update_idletasks()

    def paste(self, widget: tk.Widget) -> None:
        from .entrybox import EntryBox
        from .textbox import TextBox
        from .inputcontrol import InputBox

        if not isinstance(widget, (EntryBox, TextBox, InputBox)):
            return

        text = self.get_paste()

        if not text:
            return

        widget.set_text(text)

    def get_paste(self) -> str:
        from .app import app

        try:
            return app.root.clipboard_get().strip()
        except tk.TclError:
            return ""

    def padnum(self, num: int) -> str:
        return str(num).zfill(3)

    def random_word(self, syllables: int = 3) -> str:
        vowels = "aeiou"
        consonants = "".join(set(string.ascii_lowercase) - set(vowels))

        def con() -> str:
            return random.choice(consonants)

        def vow() -> str:
            return random.choice(vowels)

        return "".join(con() + vow() for _ in range(syllables))

    def flatten_list(self, nested_list: list[Any]) -> list[Any]:
        flat_list = []

        for item in nested_list:
            if isinstance(item, list):
                flat_list.extend(self.flatten_list(item))
            else:
                flat_list.append(item)

        return flat_list

    def random_noun(self) -> str:
        return self.random_nouns(1)[0]

    def random_nouns(self, num: int) -> list[str]:
        from .paths import paths
        from .files import files

        if not self.nouns:
            self.nouns = files.read(paths.nouns).splitlines()

        return random.sample(self.nouns, num)

    def replace_keywords(self, content: str, words: str | None = None) -> str:
        from .args import args
        from .config import config
        from .display import display

        if not args.use_keywords:
            return content

        c1 = re.escape("((")
        c2 = re.escape("))")

        def replace(what: str) -> str:
            if what == "noun":
                return self.random_noun()

            if what == "user":
                return config.name_user

            if what == "ai":
                return config.name_ai

            if what == "date":
                return self.today()

            if what == "year":
                return datetime.now().strftime("%Y")

            if what == "month":
                return datetime.now().strftime("%B")

            if what == "day":
                return datetime.now().strftime("%d")

            if what == "time":
                return self.get_time()

            if what == "time24":
                return self.get_time_24()

            if what == "now":
                return str(self.now_int())

            if what == "name":
                return display.get_tab_name()

            if words and (what == "words"):
                return words

            return ""

        if config.name_user:
            pattern = re.compile(f"{c1}name_user{c2}")
            content = pattern.sub(lambda m: replace("user"), content)

        if config.name_ai:
            pattern = re.compile(f"{c1}name_ai{c2}")
            content = pattern.sub(lambda m: replace("ai"), content)

        pattern = re.compile(f"{c1}date{c2}")
        content = pattern.sub(lambda m: replace("date"), content)

        pattern = re.compile(f"{c1}year{c2}")
        content = pattern.sub(lambda m: replace("year"), content)

        pattern = re.compile(f"{c1}month{c2}")
        content = pattern.sub(lambda m: replace("month"), content)

        pattern = re.compile(f"{c1}day{c2}")
        content = pattern.sub(lambda m: replace("day"), content)

        pattern = re.compile(f"{c1}time{c2}")
        content = pattern.sub(lambda m: replace("time"), content)

        pattern = re.compile(f"{c1}time24{c2}")
        content = pattern.sub(lambda m: replace("time24"), content)

        pattern = re.compile(f"{c1}now{c2}")
        content = pattern.sub(lambda m: replace("now"), content)

        pattern = re.compile(f"{c1}name{c2}")
        content = pattern.sub(lambda m: replace("name"), content)

        if words:
            pattern = re.compile(f"{c1}words{c2}")
            content = pattern.sub(lambda m: replace("words"), content)

        pattern = re.compile(f"{c1}noun{c2}")
        return pattern.sub(lambda m: replace("noun"), content)

    def get_emoji(self, name: str) -> str:
        from .args import args

        return getattr(args, f"emoji_{name}", "")

    def emoji_text(self, text: str, name: str) -> str:
        from .args import args

        if not args.emojis:
            return text

        emoji = self.get_emoji(name)

        if emoji:
            return f"{emoji} {text}"

        return text

    def shorten(self, text: str) -> str:
        words = re.split(r"[\s-]", text)
        return "".join(word[0].upper() for word in words if word)

    def singular_or_plural(self, num: float, singular: str, plural: str) -> str:
        if num == 1:
            return singular

        return plural

    def get_index(self, arg: str, items: list[Any]) -> int:
        if not items:
            return -1

        if arg == "first":
            index = 0
        elif arg == "second":
            index = 1
        elif arg == "third":
            index = 2
        elif arg == "last":
            index = len(items) - 1
        else:
            try:
                index = int(arg) - 1
            except ValueError:
                index = -1

        return index

    def time_ago(self, start_time: float, end_time: float) -> str:
        from .app import app

        diff = end_time - start_time
        seconds = int(diff)

        if seconds < 60:
            word = self.singular_or_plural(
                seconds, app.lang("time_second"), app.lang("time_seconds")
            )

            return f"{seconds} {word} ago"

        minutes = seconds // 60

        if minutes < 60:
            word = self.singular_or_plural(
                minutes, app.lang("time_minute"), app.lang("time_minutes")
            )

            return f"{minutes} {word} ago"

        hours = minutes / 60

        if hours < 24:
            word = self.singular_or_plural(
                hours, app.lang("time_hour"), app.lang("time_hours")
            )

            return f"{hours:.1f} {word} ago"

        days = hours / 24

        if days < 30:
            word = self.singular_or_plural(
                days, app.lang("time_day"), app.lang("time_days")
            )

            return f"{days:.1f} {word} ago"

        months = days / 30

        if months < 12:
            word = self.singular_or_plural(
                months, app.lang("time_month"), app.lang("time_months")
            )

            return f"{months:.1f} {word} ago"

        years = months / 12

        word = self.singular_or_plural(
            years, app.lang("time_year"), app.lang("time_years")
        )

        return f"{years:.1f} {word} ago"

    def smart_quotes(self, text: str, force: bool = False) -> str:
        text = text.strip()

        if (not force) and (" " not in text):
            return text

        if '"' in text:
            if text.startswith('"') and text.endswith('"'):
                return text

            if "`" not in text:
                return f"`{text}`"

            if "'" not in text:
                return f"'{text}'"

            if ("(" not in text) and (")" not in text):
                return f"({text})"

            if ("[" not in text) and ("]" not in text):
                return f"[{text}]"

            if ("{" not in text) and ("}" not in text):
                return f"{{{text}}}"

            return text

        return f'"{text}"'

    def clean_name(self, name: str) -> str:
        name = re.sub(r"[\s]", "_", name)
        name = re.sub(r"[^\w]", "_", name)
        name = re.sub(r"_+", "_", name)
        name = name.rstrip(" _").lower()

        if not name:
            name = self.random_word()

        return name

    def random_prompt(self) -> None:
        from .models import models

        noun = self.random_noun()
        text = f"Tell me about: {noun}"
        models.prompt(text)

    def remove_multiple_lines(self, text: str) -> str:
        pattern = re.compile(r"\n{3,}")
        return pattern.sub("\n\n", text)

    def is_url(self, text: str) -> bool:
        pattern = re.compile(r"https?://\S+")
        return bool(pattern.match(text))

    def shorten_path(self, text: str) -> str:
        from .args import args

        if not args.shorten_paths:
            return text

        if text.startswith("/"):
            parts = text.split("/")

            if len(parts) < 3:
                return text

            last_part = parts[-1]
            rest_parts = [part[0] for part in parts[:-1] if part]
            partstr = "/".join(rest_parts)
            return f"/{partstr}/{last_part}"

        if self.is_url(text):
            for protocol in self.protocols:
                if text.startswith(protocol):
                    return text[len(protocol) :]

        return text

    def chars_to_kb(self, chars: int) -> float:
        num = chars / 1024
        return round(num, 2)

    def clean_text(self, text: str) -> str:
        allowed = (" ", "-", "_")
        return "".join(e for e in text if e.isalnum() or (e in allowed))

    def remove_multiple_spaces(self, text: str) -> str:
        return " ".join(text.split())

    def remove_multiple_spaces_last(self, text: str) -> str:
        parts = text.rsplit(" ", 1)

        if len(parts) == 2:
            return f"{parts[0].rstrip()} {parts[1].strip()}"

        return text.strip()

    def replace_linebreaks(self, text: str) -> str:
        text = " ".join(text.split("\n"))
        return self.remove_multiple_spaces(text)

    def smart_spacing(self, left: str, text: str, right: str) -> str:
        if left and not left[-1].isspace():
            text = f" {text}"

        if right and not right[0].isspace():
            text = f"{text} "

        return text

    def get_words(self, text: str) -> list[str]:
        return re.findall(r"\w+", text)

    def trim_words(self, text: str, length: int) -> str:
        trimmed = ""

        if len(text) <= length:
            trimmed = text
        else:
            trimmed = text[:length]
            space_index = trimmed.rfind(" ")

            if space_index > -1:
                diff = len(trimmed) - len(trimmed[:space_index])

                if diff < shared.trim_threshold:
                    trimmed = trimmed[:space_index]

        return trimmed.strip()

    def remove_trails(self, text: str) -> str:
        return text.rstrip(" ,.;")

    def compact_text(self, text: str, length: int) -> str:
        text = self.replace_linebreaks(text).strip()
        text = self.trim_words(text, length)
        return self.remove_trails(text)

    def model_name(self, text: str) -> str:
        text = text.split("::")[-1]
        return text.split("/")[-1]

    def split_long(self, text: str, length: int = 0) -> str:
        if not length:
            length = shared.split_long_length

        if len(text) >= length:
            half = len(text) // 2
            first_half = text[:half]
            second_half = text[half:]

            return f"{first_half}\n{second_half}"

        return text

    def fill_recent(
        self,
        menu: Menu,
        items: list[str],
        value: str,
        cmd: Callable[..., Any],
        label: bool = True,
        short: bool = False,
        alt_cmd: Callable[..., Any] | None = None,
        ignore: list[str] | None = None,
    ) -> None:
        from .app import app
        from .args import args

        if not items:
            return

        if label:
            menu.add(text=app.lang("ctx_recent"), disabled=True)

        def forget(item: str) -> None:
            if alt_cmd:
                alt_cmd(item)

        def add_item(item: str) -> None:
            if item == value:
                if not args.current_recent_item:
                    return

            text = item

            if short:
                text = self.shorten_path(text)

            text = text[: args.list_item_width]
            text = self.replace_linebreaks(text)

            menu.add(
                text=text,
                command=lambda e: cmd(item),
                alt_command=lambda e: forget(item),
            )

        for item in items:
            if ignore and (item in ignore):
                continue

            add_item(item)

    def no_break(self, text: str) -> str:
        return text.replace(" ", "\u00a0")

    def untab_text(self, text: str) -> str:
        lines = text.splitlines()
        spaces = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
        min_space = min(spaces) if spaces else 0
        return "\n".join(line[min_space:] for line in lines)

    def check_home(self, path: Path) -> str:
        home = str(Path.home())
        spath = str(path)

        if spath.startswith(home):
            spath = "~" + spath[len(home) :]

        return spath

    def expand_home(self, path: str) -> str:
        if not path:
            return ""

        return str(Path(path).expanduser())

    def saved_path(self, path: Path) -> None:
        from .display import display

        spath = self.check_home(path)
        msg = f"Saved {spath}"
        display.print(self.emoji_text(msg, "storage"))
        display.format_text(mode="last")

    def loaded_path(self, path: Path) -> None:
        from .display import display

        spath = self.check_home(path)
        msg = f"Loaded {spath}"
        display.print(self.emoji_text(msg, "storage"))
        display.format_text(mode="last")

    def try_import(self, name: str) -> Any:
        spec = importlib.util.find_spec(name)

        if spec is not None:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)  # type: ignore
            return module

        return None

    def is_float(self, text: str) -> bool:
        try:
            float(text)
        except ValueError:
            return False
        else:
            return True

    def is_bool_true(self, text: str) -> bool:
        return text.lower() in ["true", "yes", "1"]

    def is_bool_false(self, text: str) -> bool:
        return text.lower() in ["false", "no", "0"]

    def get_list(self, text: str) -> list[str]:
        value = text.split(",")
        return [item.strip() for item in value if item.strip()]

    def empty_string(self, text: str) -> str:
        if re.fullmatch(r"[\"']\s*[\"']", text):
            return ""

        return text

    def delimiter(self) -> str:
        from .args import args

        return args.delimiter or ":"

    def clamp(self, value: int, min_value: int, max_value: int) -> int:
        return max(min(value, max_value), min_value)

    def cmd_value(self, cmd: str, separator: str = " ") -> tuple[str, str]:
        cmd = cmd.strip()

        if separator not in cmd:
            return cmd, ""

        split = cmd.split(separator, 1)
        key = split[0].strip()
        value = split[1].strip()
        return key, value

    def time_in(self, text: str, time_start: float, time_end: float) -> str:
        from .app import app

        num = int(time_end - time_start)

        secs = utils.singular_or_plural(
            num, app.lang("time_second"), app.lang("time_seconds")
        )

        return f"Image generated in {num} {secs}"

    def fix_url(self, url: str) -> str:
        for protocol in self.protocols:
            if url.startswith(protocol):
                return url

        return f"{self.protocols[1]}{url}"

    def dprint(self, what: str, *args: Any) -> None:
        if what not in self.dprint_texts:
            self.dprint_texts.append(what)

        now = self.now_int()
        text = ", ".join(str(a) for a in args)
        full_text = ""

        if (now - self.last_dprint) > 2:
            full_text = "-------------\n"

        index = self.dprint_texts.index(what) + 1
        full_text += f"{index} -> {text}\n"
        self.last_dprint = now
        self.msg(full_text)

    def get_shell(self) -> str:
        env = os.environ.get("SHELL", "/bin/bash")

        if "fish" in env:
            shell = "fish"
        elif "zsh" in env:
            shell = "zsh"
        else:
            shell = "bash"

        return shell

    def clean_lines(self, s: str) -> str:
        return re.sub(r"\n[\s\n]*\n", "\n\n", s)

    def strip_thoughts(self, text: str) -> str:
        return re.sub(r"^\s*<think>.*?</think>\s*", "", text, flags=re.DOTALL)

    def get_thoughts(self, text: str) -> str:
        match = re.search(r"<think>(.*?)</think>", text, flags=re.DOTALL)

        if match:
            return match.group(1).strip()

        return ""

    def split_thoughts(self, text: str) -> tuple[str, str]:
        thoughts = self.get_thoughts(text)
        response = self.strip_thoughts(text)
        return thoughts, response

    def is_tab_page(self, text: str) -> bool:
        return text.lower().startswith("tab:")

    def extract_tab_page(self, tbf: str) -> tuple[Any, Any]:
        match = re.search(r":\s*([^(]+?)(?:\s*\(([^)]+)\))?\s*$", tbf)

        if match:
            id_ = match.group(1).strip()
            mode = match.group(2)
            return id_, mode

        return None, None

    def clean_color(self, text: str) -> str:
        text = text.lower().strip()

        if text.startswith("#") and len(text) == 9:
            return text[:7]

        if text.startswith("rgb"):
            match = re.search(r"rgba?\((.*?)\)", text)

            if match:
                parts = [p.strip() for p in match.group(1).split(",")]

                if len(parts) >= 3:
                    try:
                        r = int(parts[0])
                        g = int(parts[1])
                        b = int(parts[2])
                        r = max(0, min(255, r))
                        g = max(0, min(255, g))
                        b = max(0, min(255, b))
                        return f"#{r:02x}{g:02x}{b:02x}"
                    except ValueError:
                        pass

        return text

    def is_color(self, text: str) -> bool:
        from .app import app

        if not text:
            return False

        text = self.clean_color(text)

        try:
            app.root.winfo_rgb(text)
            return True
        except tk.TclError:
            return False

    def get_text_color(self, color: str) -> str:
        from .app import app

        try:
            rgb = app.root.winfo_rgb(color)
            r, g, b = rgb[0] // 256, rgb[1] // 256, rgb[2] // 256
            luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255

            if luminance > 0.5:
                return "#000000"

            return "#ffffff"
        except tk.TclError:
            return "#ffffff"

    def get_terminal(self) -> str:
        from .args import args

        terminals = [
            "x-terminal-emulator",
            "konsole",
            "gnome-terminal",
            "xfce4-terminal",
            "alacritty",
            "kitty",
            "xterm",
        ]

        if args.terminal:
            term_cmd = args.terminal
        else:
            term_cmd = "xterm"

            for t in terminals:
                if shutil.which(t):
                    term_cmd = t
                    break

        return term_cmd

    def get_hover_color(self, color: str) -> str:
        from .app import app

        r, g, b = app.root.winfo_rgb(color)
        brightness = (r + g + b) / 3 / 256
        factor = 1.3 if brightness < 128 else 0.7
        hr = min(int((r >> 8) * factor), 255)
        hg = min(int((g >> 8) * factor), 255)
        hb = min(int((b >> 8) * factor), 255)
        return f"#{hr:02x}{hg:02x}{hb:02x}"

    def get_dim_color(self, color: str) -> str:
        from .app import app

        try:
            r, g, b = app.root.winfo_rgb(color)
            hr = min(int((r >> 8) * 0.5), 255)
            hg = min(int((g >> 8) * 0.5), 255)
            hb = min(int((b >> 8) * 0.5), 255)
            return f"#{hr:02x}{hg:02x}{hb:02x}"
        except tk.TclError:
            return color

    def slug(self, text: str) -> str:
        return text.replace(" ", "-")

    def check_dot(self, text: str) -> str:
        if not text:
            return ""

        chars = [".", ",", ";", "!", "?"]

        if text[-1] in chars:
            return text + " "

        return text + ". "

    def parse_toml(self, value: str) -> Any:
        value = value.strip()

        if not value:
            return {}

        try:
            return tomllib.loads(value)
        except tomllib.TOMLDecodeError as e:
            self.error(e)

        return {}

    def mix_invisible(self, text: str) -> str:
        mid_index = len(text) // 2
        return text[:mid_index] + "\u200b" + text[mid_index:]

    def make_promptlink(self, prompt: str, label: str = "") -> str:
        from .args import args

        if not label:
            label = prompt

        pl = args.promptlink
        return f"{pl}{prompt}{pl}{label}{pl}"

    def make_filelink(self, path: str, label: str = "") -> str:
        from .args import args

        if not label:
            label = path

        fl = args.filelink
        return f"{fl}{path}{fl}{label}{fl}"

    def make_tablink(self, tab_id: str, label: str = "") -> str:
        from .args import args

        if not label:
            label = tab_id

        tl = args.tablink
        return f"{tl}{tab_id}{tl}{label}{tl}"

    def make_commandlink(self, command: str, label: str = "") -> str:
        from .args import args

        if not label:
            label = command

        cl = args.commandlink
        return f"{cl}{command}{cl}{label}{cl}"

    def make_scriptlink(self, script_name: str, label: str = "") -> str:
        from .args import args

        if not label:
            label = script_name

        sl = args.scriptlink
        return f"{sl}{script_name}{sl}{label}{sl}"

    def get_section(self, section: str, text: str) -> str:
        section = section.strip()
        text = text.strip()
        section_dict = self.parse_section(section)

        for key, value in section_dict.items():
            if key.lower() == text.lower():
                return value["value"]

        return ""

    def parse_section(self, section: str) -> dict[str, dict[str, str]]:
        from .args import args

        section_dict: dict[str, dict[str, str]] = {}

        if not section:
            return section_dict

        lines = section.split("\n")
        current_key = None
        current_value: list[str] = []

        for line in lines:
            if line.startswith(args.section_start) and (args.section_end in line):
                if current_key:
                    section_dict[current_key]["value"] = "\n".join(
                        current_value
                    ).strip()

                part1, part2 = line.split(args.section_end, 1)
                current_key = part1[len(args.section_start) :].strip()
                section_dict[current_key] = {"value": "", "extra": part2.strip()}
                current_value = []
            elif current_key:
                current_value.append(line)

        if current_key:
            section_dict[current_key]["value"] = "\n".join(current_value).strip()

        return section_dict


utils = Utils()
