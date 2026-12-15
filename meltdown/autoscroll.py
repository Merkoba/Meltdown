from __future__ import annotations

# Standard
from typing import Any

# Modules
from .app import app
from .args import args
from .utils import utils


class AutoScrollJob:
    def __init__(
        self, tab_id: str, delay: int | None = None, persistent: bool = False
    ) -> None:
        self.tab_id = tab_id
        self.enabled = False
        self.direction = "down"
        self.persistent = persistent or args.hard_autoscroll
        self.timer_start: str | None = None
        self.timer_check: str | None = None

        if AutoScroll.last_delay is not None:
            default_delay = AutoScroll.last_delay
        else:
            default_delay = args.autoscroll_delay

        self.delay = utils.clamp(
            delay or default_delay, AutoScroll.min_delay, AutoScroll.max_delay
        )


class AutoScroll:
    delay_diff = 100
    min_delay = 100
    max_delay = 5000
    last_delay: int | None = None

    def __init__(self) -> None:
        self.jobs: dict[str, AutoScrollJob] = {}

    def get_job(self, tab_id: str) -> AutoScrollJob:
        if tab_id not in self.jobs:
            self.jobs[tab_id] = AutoScrollJob(tab_id)

        return self.jobs[tab_id]

    def get_tab_id(self, tab_id: str | None = None) -> str | None:
        if tab_id:
            return tab_id

        from .display import display

        tab = display.get_current_tab()

        if tab:
            return tab.tab_id

        return None

    def is_enabled(self, tab_id: str | None = None) -> bool:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return False

        return self.get_job(tab_id).enabled

    def get_direction(self, tab_id: str | None = None) -> str:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return "down"

        return self.get_job(tab_id).direction

    def start(
        self,
        direction: str | None = None,
        start_delay: int | None = None,
        delay: int | None = None,
        tab_id: str | None = None,
        persistent: bool = False,
    ) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        if tab_id in self.jobs:
            old_job = self.jobs[tab_id]

            if old_job.timer_start:
                app.root.after_cancel(old_job.timer_start)

            if old_job.timer_check:
                app.root.after_cancel(old_job.timer_check)

        job = AutoScrollJob(tab_id, delay=delay, persistent=persistent)
        self.jobs[tab_id] = job
        self.update_text(tab_id=tab_id)

        def action() -> None:
            self.do_start(direction, tab_id=tab_id)

        if start_delay:
            job.timer_start = app.root.after(start_delay, lambda: action())
        else:
            action()

    def do_start(self, direction: str | None = None, tab_id: str | None = None) -> None:
        from .display import display

        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)

        if job.enabled:
            return

        tab = display.get_tab(tab_id)

        if not tab:
            return

        if not direction:
            direction = "down"

        if direction == "up":
            if tab.get_output().yview()[0] <= 0.0001:
                if not job.persistent:
                    return
        elif direction == "down":
            if tab.get_output().is_at_bottom():
                if not job.persistent:
                    return
        else:
            return

        job.direction = direction
        job.enabled = True
        tab.get_bottom().on_autoscroll_enabled()
        tab.get_output().auto_bottom = False
        self.schedule_autoscroll(tab_id=tab_id)

    def stop(
        self, check: bool = False, tab_id: str | None = None, force: bool = False
    ) -> None:
        from .display import display

        if check:
            if not args.autoscroll_interrupt:
                return

        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)

        if job.persistent and (not force):
            return

        if job.timer_start:
            app.root.after_cancel(job.timer_start)
            job.timer_start = None

        if job.timer_check:
            app.root.after_cancel(job.timer_check)
            job.timer_check = None

        if not job.enabled:
            return

        job.enabled = False
        tab = display.get_tab(tab_id)

        if not tab:
            return

        tab.get_bottom().on_autoscroll_disabled()

    def toggle(
        self,
        direction: str | None = None,
        tab_id: str | None = None,
        force: bool = False,
    ) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)

        if not direction:
            direction = "down"

        if job.enabled:
            self.stop(tab_id=tab_id, force=force)
        else:
            self.start(direction=direction, tab_id=tab_id)

    def check(self, tab_id: str | None = None) -> None:
        from .display import display

        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)

        if not job.enabled:
            return

        tab = display.get_tab(tab_id)

        if not tab:
            return

        if job.persistent:
            if job.direction == "up":
                if tab.get_output().yview()[0] <= 0.0001:
                    self.schedule_autoscroll(tab_id=tab_id)
                    return
            elif job.direction == "down":
                if tab.get_output().is_at_bottom():
                    self.schedule_autoscroll(tab_id=tab_id)
                    return

        if job.direction == "up":
            display.scroll_up(tab_id=tab_id, is_autoscroll=True)
        else:
            display.scroll_down(tab_id=tab_id, is_autoscroll=True)

        self.schedule_autoscroll(tab_id=tab_id)

    def schedule_autoscroll(self, tab_id: str | None = None) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)

        if job.timer_check:
            app.root.after_cancel(job.timer_check)
            job.timer_check = None

        if args.smooth_autoscroll:
            delay = max(1, int(job.delay / max(1, args.scroll_pixels)))
        else:
            delay = job.delay

        job.timer_check = app.root.after(delay, lambda: self.check(tab_id=tab_id))

    def faster(self, tab_id: str | None = None) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)
        delay = max(job.delay - self.delay_diff, self.min_delay)
        self.update_delay(delay, tab_id=tab_id)

    def slower(self, tab_id: str | None = None) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)
        delay = min(job.delay + self.delay_diff, self.max_delay)
        self.update_delay(delay, tab_id=tab_id)

    def slowest(self, tab_id: str | None = None) -> None:
        self.update_delay(self.max_delay, tab_id=tab_id)

    def fastest(self, tab_id: str | None = None) -> None:
        self.update_delay(self.min_delay, tab_id=tab_id)

    def update_delay(self, delay: int, tab_id: str | None = None) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)
        job.delay = delay
        AutoScroll.last_delay = delay
        self.update_text(tab_id=tab_id)

    def update_text(self, tab_id: str | None = None) -> None:
        from .display import display

        tabs: list[Any]

        if tab_id:
            tabs = [display.get_tab(tab_id)]
        else:
            tabs = display.get_tabs()

        for tab in tabs:
            if not tab:
                continue

            tab.get_bottom().autoscroll_button.set_text(
                self.get_text(tab_id=tab.tab_id)
            )

    def get_text(self, tab_id: str | None = None) -> str:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return ""

        job = self.get_job(tab_id)
        a = job.delay - self.min_delay
        b = self.max_delay - self.min_delay
        perc = 100 - int((a / b) * 100)
        return f"{app.lang('autoscroll')} ({perc})"

    def reset(self, tab_id: str | None = None) -> None:
        tab_id = self.get_tab_id(tab_id)

        if not tab_id:
            return

        job = self.get_job(tab_id)
        delay = args.autoscroll_delay
        job.delay = utils.clamp(delay, self.min_delay, self.max_delay)
        self.update_text(tab_id=tab_id)

    def remove(self, tab_id: str) -> None:
        job = self.jobs.get(tab_id)

        if not job:
            return

        if job.timer_start:
            app.root.after_cancel(job.timer_start)

        if job.timer_check:
            app.root.after_cancel(job.timer_check)

        del self.jobs[tab_id]


autoscroll = AutoScroll()
