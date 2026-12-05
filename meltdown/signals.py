from __future__ import annotations

# Standard
from pathlib import Path
from typing import Any

# Modules
from .args import args
from .utils import utils
from .files import files
from .display import display
from .formats import formats

# Libraries
import requests  # type: ignore


class Signals:
    def __init__(self) -> None:
        self.timeout = 10

    def read_signals(self) -> Any | None:
        path = Path(args.signals)

        if not path.exists():
            return None

        return files.load(path)

    def run(self, name: str) -> None:
        if not args.signals:
            display.print("Signals file path not set.")
            return

        messages = display.has_messages()
        ignored = display.is_ignored()

        if (not messages) or ignored:
            return

        try:
            signals = self.read_signals()
        except BaseException as e:
            utils.error(e)
            display.print("Can't read the signals file.")
            return

        if not signals:
            display.print("Signals file is empty.")
            return

        if name not in signals:
            display.print("That signal does not exist.")
            return

        signal = signals[name]
        required = ["url", "content"]

        if not all(key in signal for key in required):
            display.print("The signal is not configured properly.")
            return

        url = signal.get("url")
        content_key = signal.get("content")
        length = signal.get("length", 0)
        method = signal.get("method", "post")
        method_lower = method.lower()

        if method_lower not in ["post", "get", "put"]:
            display.print("Invalid method.")
            return

        items = signal.get("items", "all")
        format_ = signal.get("format", "json")
        single = signal.get("single", False)
        content = self.get_content(format_, items)

        if not content:
            display.print("No content to send.")
            return

        if single:
            content = content.replace("\n", " ").strip()

        if length > 0:
            content = content[:length].strip()

        data = signal.get("data", {})

        for key, value in data.items():
            if isinstance(value, str):
                data[key] = utils.replace_keywords(value)

        data[content_key] = content
        res: Any = None

        try:
            if method_lower == "get":
                res = requests.get(url, params=data, timeout=self.timeout)
            elif method_lower == "post":
                res = requests.post(url, data=data, timeout=self.timeout)
            elif method_lower == "put":
                res = requests.put(url, data=data, timeout=self.timeout)
        except requests.exceptions.RequestException as e:
            utils.error(e)
            display.print("Signal error.")
            return

        # Any 2xx status counts as success (e.g. 201 Created, 204 No Content)
        if (res is None) or (not res.ok):
            display.print("Signal error.")
            return

        display.print("Signal sent.")

    def get_content(self, format_: str = "json", mode: str = "all") -> str | None:
        tabconvo = display.get_tab_convo()

        if not tabconvo:
            return None

        if not tabconvo.convo.items:
            return None

        if format_ == "text":
            text = formats.get_text(tabconvo.convo, mode=mode)
        elif format_ == "json":
            text = formats.get_json(tabconvo.convo, mode=mode)
        elif format_ == "markdown":
            text = formats.get_markdown(tabconvo.convo, mode=mode)
        else:
            return None

        return text.strip() or None


signals = Signals()
