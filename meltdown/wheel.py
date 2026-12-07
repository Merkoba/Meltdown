from __future__ import annotations

# Standard
from typing import Any
from collections.abc import Callable

# A bind function like widget.bind or ButtonBox.set_bind
Binder = Callable[[str, Callable[..., Any]], Any]
Handler = Callable[[Any], Any]


class Wheel:
    """
    Mouse wheel bindings that work on both Tk 8 and Tk 9.

    Tk 8 on X11 reports the wheel as <Button-4> / <Button-5>.
    Tk 9 reports it as <MouseWheel> with a signed delta on every platform,
    and the Button-4/5 events never fire. Horizontal scrolling
    (tilt wheel, touchpad) arrives as <Shift-MouseWheel> in Tk 9.

    Both styles are bound, only one of them fires on a given Tk version.
    """

    def bind(
        self,
        binder: Binder,
        up: Handler,
        down: Handler,
        modifier: str = "",
    ) -> None:
        """Bind wheel up/down handlers, with an optional modifier like 'Control'."""
        prefix = f"{modifier}-" if modifier else ""
        binder(f"<{prefix}Button-4>", up)
        binder(f"<{prefix}Button-5>", down)
        binder(f"<{prefix}MouseWheel>", lambda e: self.dispatch(e, up, down))

    def dispatch(self, event: Any, up: Handler, down: Handler) -> Any:
        """Route a <MouseWheel> event to up or down based on the delta sign."""
        delta = getattr(event, "delta", 0)

        if delta > 0:
            return up(event)

        if delta < 0:
            return down(event)

        return None


wheel = Wheel()
