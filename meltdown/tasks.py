from __future__ import annotations

# Standard
import re
import threading
from typing import ClassVar

# Modules
from .app import app
from .args import args
from .commands import commands
from .utils import utils
from .display import display


class Task:
    def __init__(self, seconds: int, cmds: str, now: bool) -> None:
        self.seconds = seconds
        self.cmds = cmds
        self.now = now
        self.first = False
        Tasks.items.append(self)
        self.start()

    def start(self) -> None:
        thread = threading.Thread(target=lambda: self.check())
        thread.daemon = True
        thread.start()

    def run(self) -> None:
        # Called from the task thread, commands must run on the Tk main loop
        app.root.after(0, lambda: commands.exec(self.cmds))

    def check(self) -> None:
        if not args.quiet:
            msg = (
                f"{app.lang('task_running')} {self.seconds} {app.lang('time_seconds')}"
            )

            utils.msg(msg)

        utils.sleep(1)

        while True:
            Tasks.enabled.wait()

            if not self.first:
                if self.now:
                    self.run()

                self.first = True

            slept = 0

            while slept < self.seconds:
                if not Tasks.enabled.is_set():
                    break

                utils.sleep(1)
                slept += 1

            if Tasks.enabled.is_set():
                self.run()


class Tasks:
    enabled = threading.Event()
    enabled.set()
    items: ClassVar[list[Task]] = []

    @staticmethod
    def enable(feedback: bool = True) -> None:
        if Tasks.enabled.is_set():
            return

        if feedback:
            display.print(app.lang("tasks_enabled"))

        Tasks.enabled.set()
        app.set_title()

    @staticmethod
    def disable(feedback: bool = True) -> None:
        if not Tasks.enabled.is_set():
            return

        if feedback:
            display.print(app.lang("tasks_disabled"))

        Tasks.enabled.clear()
        app.set_title()

    def start_all(self) -> None:
        if not args.start_tasks:
            Tasks.disable(False)

        prefix = utils.escape_regex(args.command_prefix)
        pattern = rf"^((?P<time>\d+(?:\.\d+)?)(?P<unit>s|m|h|d)?\s+(?P<commands>.*?)(?:\s*(?P<now>{prefix}now))?$)"

        for task in args.tasks:
            if not task:
                continue

            match = re.match(pattern, task)

            if not match:
                continue

            try:
                time = float(match.group("time"))
            except ValueError as e:
                utils.error(e)
                continue

            unit = match.group("unit")

            if unit == "m":
                time *= 60
            elif unit == "h":
                time *= 60 * 60
            elif unit == "d":
                time *= 60 * 60 * 24

            cmds = match.group("commands")

            if match.group("now"):
                now = True
            else:
                now = False

            if time < 1:
                continue

            Task(int(time), cmds, now)

        app.set_title()


tasks = Tasks()
