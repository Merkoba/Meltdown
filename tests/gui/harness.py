"""Shared machinery for the live GUI tests.

Each scenario runs the real application against a throwaway profile, drives it
from inside the Tk main loop, and reports every error that shows up on the way.
Use run.sh to launch them, it provides the virtual display and the profile.
"""

from __future__ import annotations

# Standard
import os
import re
import sys
import traceback
from pathlib import Path
from typing import Any
from collections.abc import Callable


def prepare(extra: list[str] | None = None) -> Path:
    """Point the app at the test profile. Call this before importing meltdown."""
    if len(sys.argv) < 2:
        sys.exit("Usage: <scenario>.py <profile directory>")

    base = Path(sys.argv[1]).resolve()

    sys.argv = [
        "meltdown",
        "--config-dir",
        str(base / "config"),
        "--data-dir",
        str(base / "data"),
        "--media-dir",
        str(base / "media"),
        "--profile",
        "guitest",
        "--force",
        "--no-confirm-exit",
        "--no-confirm-close",
        "--no-confirm-clear",
        "--no-confirm-delete",
        "--no-pdf-open",
        *(extra or []),
    ]

    return base


class Harness:
    def __init__(self) -> None:
        self.errors: list[tuple[str, str, str]] = []
        self.spawned: list[tuple[str, list[str]]] = []
        self.checks: list[tuple[str, bool]] = []
        self.current = "startup"
        self.expected: list[str] = []
        self.real_exit: Callable[..., Any] | None = None

    def describe(self, exc: BaseException) -> str:
        """One line with the error and the place it came from."""
        message = "".join(traceback.format_exception_only(type(exc), exc)).strip()
        frames = traceback.format_tb(exc.__traceback__)
        where = frames[-1].strip().replace("\n", " ") if frames else ""
        return f"{message[:260]} @ {where[:220]}"

    def record(self, kind: str, detail: str | BaseException) -> None:
        if isinstance(detail, BaseException):
            detail = self.describe(detail)

        if any(text in detail for text in self.expected):
            return

        self.errors.append((self.current, kind, detail))

    def check(self, name: str, condition: Any, extra: str = "") -> None:
        """Record a named pass/fail assertion."""
        passed = bool(condition)
        self.checks.append((name, passed))
        print(("PASS " if passed else "FAIL ") + name, extra, flush=True)

    def wait(self, ms: int) -> None:
        """Let the main loop run for a while."""
        import tkinter as tk
        from meltdown.app import app

        var = tk.IntVar(app.root)
        app.root.after(ms, lambda: var.set(1))
        app.root.wait_variable(var)

    def guarded(self, label: str, action: Callable[[], Any]) -> None:
        """Run one step, recording whatever it raises under the given label."""
        self.current = label

        try:
            action()
        except Exception as e:
            self.record("exception", e)

    def event(self, widget: Any, sequence: str, **options: Any) -> None:
        """Send a synthetic event, emulating the ones Tk refuses to generate."""
        multi = re.match(r"<(Double|Triple)-Button-(\d)>", sequence)

        if multi:
            count = 2 if multi.group(1) == "Double" else 3
            button = multi.group(2)

            for _ in range(count):
                widget.event_generate(f"<ButtonPress-{button}>", **options)
                widget.event_generate(f"<ButtonRelease-{button}>", **options)

            return

        if ("Focus" in sequence) or (sequence in ("<Enter>", "<Leave>")):
            options.pop("x", None)
            options.pop("y", None)

        widget.event_generate(sequence, **options)

    def cleanup(self) -> None:
        """Stop streams and scripts, and close every menu and dialog."""
        from meltdown.menus import Menu
        from meltdown.models import models
        from meltdown.dialogs import Dialog
        from meltdown.scripts import scripts

        try:
            models.stream_handler.stop_all_streams()
            scripts.stop_all()
            Menu.hide_all()

            for dialog in list(Dialog.dialog_stack):
                dialog.on_hide_event = None
                dialog.hide()
        except Exception as e:
            self.record("cleanup", e)

    def sandbox(self) -> None:
        """Keep the app from launching programs, reaching the network or exiting."""
        import requests
        from meltdown.app import app

        def run_command(cmd: list[str], stdin: str | None = None) -> None:
            self.spawned.append((self.current, [str(part)[:60] for part in cmd]))

        def file_dialog(*args: Any, **kwargs: Any) -> Any:
            return [] if kwargs.get("multiple") else ""

        def blocked(*args: Any, **kwargs: Any) -> Any:
            raise requests.exceptions.ConnectionError("blocked in test")

        def fake_exit(*args: Any, **kwargs: Any) -> None:
            self.spawned.append((self.current, ["EXIT"]))

        self.real_exit = app.exit
        self.expected.append("blocked in test")
        app.run_command = run_command  # type: ignore[method-assign]
        app.file_dialog = file_dialog  # type: ignore[method-assign]
        app.exit = fake_exit  # type: ignore[method-assign]
        requests.post = blocked
        requests.get = blocked
        requests.put = blocked

    def use_generator(self) -> None:
        """Make the fake 'Generator' model the only usable one, no API key needed."""
        from meltdown.config import config
        from meltdown.models import models

        original = models.get_api_keys

        # Commands under test can switch models, and a real one with a saved
        # key would send real requests. Refusing its keys ends the stream early.
        def only_generator(job: Any, model: str = "", show_error: bool = True) -> bool:
            if (model or job.model) != "Generator":
                return False

            return original(job, model, show_error)

        models.get_api_keys = only_generator  # type: ignore[method-assign]
        config.models = ["Generator"]

    def fill(self, tab_id: str, texts: list[str]) -> None:
        """Put one conversation item per text in a tab and render it."""
        from meltdown.display import display

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        for index, text in enumerate(texts):
            item = {
                "user": f"prompt {index} `x`",
                "ai": text,
                "model": "Generator",
                "date": 1.0,
            }

            tabconvo.convo.add(item)

        display.reset_tab(tabconvo.tab)
        tabconvo.convo.print()

    def ensure_content(self, texts: list[str], minimum: int = 2) -> None:
        """Make sure there is a current tab with something in it."""
        from meltdown.display import display

        if display.num_tabs() == 0:
            display.make_tab("refill")

        tabconvo = display.get_tab_convo()

        if not tabconvo:
            return

        if tabconvo.tab.mode == "ignore":
            return

        if len(tabconvo.convo.items) < minimum:
            self.fill(display.current_tab, texts)
            self.wait(150)

    def failed(self) -> bool:
        return bool(self.errors) or any(not passed for _, passed in self.checks)

    def report(self) -> None:
        if self.checks:
            passed = sum(1 for _, ok in self.checks if ok)
            print(f"CHECKS {passed} / {len(self.checks)}", flush=True)

        if self.spawned:
            programs = sorted({cmd[0] for _, cmd in self.spawned})
            print(f"INTERCEPTED {len(self.spawned)} {programs}", flush=True)

        print(f"ERRORS {len(self.errors)}", flush=True)
        seen = set()

        for error in self.errors:
            key = error[1:]

            if key in seen:
                continue

            seen.add(key)
            print("  ", error, flush=True)

    def finish(self) -> None:
        """Print the results and leave through the normal exit path."""
        from meltdown.app import app

        self.cleanup()
        self.report()
        exit_fn = self.real_exit or app.exit
        app.root.after(1500, lambda: exit_fn(force=True))

        # Last resort if the normal exit hangs
        app.root.after(9000, lambda: os._exit(3))

    def run(self, steps: Callable[[], None]) -> None:
        """Start the app and run the steps once its main loop is going."""
        from meltdown.app import app
        from meltdown.utils import utils
        import meltdown.main as mainmod

        original_run = app.run

        def on_callback_error(exc_type: Any, exc: Any, tb: Any) -> None:
            self.record("tk callback", exc.with_traceback(tb))

        def on_error(error: str | BaseException) -> None:
            self.record("utils.error", repr(error)[:300])

        def body() -> None:
            try:
                steps()
            except Exception as e:
                self.record("harness", e)
            finally:
                self.finish()

        def patched_run() -> None:
            app.root.report_callback_exception = on_callback_error
            utils.error = on_error  # type: ignore[method-assign]
            app.root.after(800, body)
            original_run()

        app.run = patched_run  # type: ignore[method-assign]
        mainmod.main()
        print("EXITED CLEANLY", flush=True)
        sys.exit(1 if self.failed() else 0)
