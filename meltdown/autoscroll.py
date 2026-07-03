from __future__ import annotations

# Modules
from .app import app
from .args import args
from .utils import utils


class AutoScroll:
    def __init__(self) -> None:
        self.enabled = False
        self.direction = "down"
        self.delay_diff = 100
        self.delay = 1000
        self.min_delay = 100
        self.max_delay = 5000
        self.timer_start: str = ""
        self.timer_check: str = ""

    def setup(self) -> None:
        self.delay = utils.clamp(args.autoscroll_delay, self.min_delay, self.max_delay)

    def start(
        self,
        direction: str | None = None,
        delay: int | None = None,
        tab_id: str | None = None,
    ) -> None:
        if self.timer_start:
            app.root.after_cancel(self.timer_start)
            self.timer_start = ""

        def action() -> None:
            self.do_start(direction, tab_id=tab_id)

        if delay:
            self.timer_start = app.root.after(delay, lambda: action())
        else:
            action()

    def do_start(self, direction: str | None = None, tab_id: str | None = None) -> None:
        from .display import display

        if self.enabled:
            return

        if tab_id:
            tab = display.get_tab(tab_id)
        else:
            tab = display.get_current_tab()

        if not tab:
            return

        if not direction:
            direction = "down"

        if direction == "up":
            if tab.get_output().yview()[0] <= 0.0001:
                return
        elif direction == "down":
            if tab.get_output().is_at_bottom():
                return
        else:
            return

        self.direction = direction
        self.enabled = True
        tab.get_bottom().on_autoscroll_enabled()
        tab.get_output().auto_bottom = False
        self.schedule_autoscroll()

    def stop(self, check: bool = False, tab_id: str | None = None) -> None:
        from .display import display

        if check:
            if not args.autoscroll_interrupt:
                return

        if self.timer_start:
            app.root.after_cancel(self.timer_start)
            self.timer_start = ""

        if self.timer_check:
            app.root.after_cancel(self.timer_check)
            self.timer_check = ""

        if not self.enabled:
            return

        self.enabled = False

        if tab_id:
            tab = display.get_tab(tab_id)
        else:
            tab = display.get_current_tab()

        if not tab:
            return

        tab.get_bottom().on_autoscroll_disabled()

    def toggle(self, direction: str | None = None) -> None:
        if not direction:
            direction = "down"

        if self.enabled:
            if direction != self.direction:
                self.direction = direction
                return

            self.stop()
        else:
            self.start(direction=direction)

    def check(self) -> None:
        from .display import display

        if self.delay < 100:
            return

        if not self.enabled:
            return

        if self.direction == "up":
            display.scroll_up(is_autoscroll=True)
        else:
            display.scroll_down(is_autoscroll=True)

        self.schedule_autoscroll()

    def schedule_autoscroll(self) -> None:
        if self.timer_check:
            app.root.after_cancel(self.timer_check)
            self.timer_check = ""

        if args.smooth_autoscroll:
            delay = int(self.delay / args.scroll_pixels)

            if delay < 1:
                delay = 1
        else:
            delay = self.delay

        self.timer_check = app.root.after(delay, lambda: self.check())

    def faster(self) -> None:
        delay = max(self.delay - self.delay_diff, self.min_delay)
        self.update_delay(delay)

    def slower(self) -> None:
        delay = min(self.delay + self.delay_diff, self.max_delay)
        self.update_delay(delay)

    def slowest(self) -> None:
        self.update_delay(self.max_delay)

    def fastest(self) -> None:
        self.update_delay(self.min_delay)

    def update_delay(self, delay: int) -> None:
        self.delay = delay
        self.update_text()

    def update_text(self) -> None:
        from .display import display

        for tab in display.get_tabs():
            tab.get_bottom().autoscroll_button.set_text(self.get_text())

    def get_text(self) -> str:
        a = self.delay - self.min_delay
        b = self.max_delay - self.min_delay
        perc = 100 - int((a / b) * 100)
        return f"{app.lang('autoscroll')} ({perc})"

    def reset(self) -> None:
        self.setup()
        self.update_text()


autoscroll = AutoScroll()
