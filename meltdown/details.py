from __future__ import annotations

# Standard
from typing import TYPE_CHECKING

# Modules
from .app import app
from .tooltips import ToolTip
from .widgetutils import widgetutils


if TYPE_CHECKING:
    from .widgets import Widgets
    from .framedata import FrameData


class Details:
    def __init__(self) -> None:
        self.width_1 = 10
        self.width_2 = 7

    def yes_no_items(self) -> list[tuple[str, str]]:
        return [("yes", app.lang("cmd_yes")), ("no", app.lang("cmd_no"))]

    def make_label(
        self,
        widgets: Widgets,
        data: FrameData,
        key: str,
        label: str,
        padx: tuple[int, int] | None = None,
    ) -> None:
        label_wid = widgetutils.make_label(data, label, padx=padx)
        setattr(widgets, f"{key}_label", label_wid)
        ToolTip(label_wid, app.lang(f"tip_{key}"))

    def make_entry(
        self,
        widgets: Widgets,
        data: FrameData,
        key: str,
        width: int | None = None,
    ) -> None:
        width = width or app.theme.entry_width_small
        entry_wid = widgetutils.make_entry(data, width=width)
        setattr(widgets, key, entry_wid)
        ToolTip(entry_wid, app.lang(f"tip_{key}"))

    def make_combobux(
        self,
        widgets: Widgets,
        data: FrameData,
        key: str,
        items: list[tuple[str, str]],
        width: int | None = None,
    ) -> None:
        width = width or 15
        combo_wid = widgetutils.make_combobux(data, items=items, width=width)
        setattr(widgets, key, combo_wid)
        ToolTip(combo_wid, app.lang(f"tip_{key}"))

    def add_users(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets, data, "user", app.lang("detail_user"), padx=(0, app.theme.padx)
        )

        self.make_entry(widgets, data, "avatar_user", width=4)
        self.make_entry(widgets, data, "name_user", width=self.width_1)
        self.make_label(widgets, data, "ai", app.lang("detail_ai"))
        self.make_entry(widgets, data, "avatar_ai", width=4)
        self.make_entry(widgets, data, "name_ai", width=self.width_1)

    def add_history(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "history", app.lang("detail_history"))
        self.make_entry(widgets, data, "history")

    def add_max_tokens(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "max_tokens", app.lang("detail_tokens"))
        self.make_entry(widgets, data, "max_tokens")

    def add_search(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets,
            data,
            "search_tool",
            app.lang("detail_search"),
            padx=(0, app.theme.padx),
        )

        self.make_combobux(
            widgets, data, "search_tool", self.yes_no_items(), width=self.width_2
        )

    def add_image(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets,
            data,
            "image_tool",
            app.lang("detail_image"),
            padx=(0, app.theme.padx),
        )

        self.make_combobux(
            widgets, data, "image_tool", self.yes_no_items(), width=self.width_2
        )

    def add_memory(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets,
            data,
            "memory_tool",
            app.lang("detail_memory"),
            padx=(0, app.theme.padx),
        )

        self.make_combobux(
            widgets, data, "memory_tool", self.yes_no_items(), width=self.width_2
        )

    def add_document(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets,
            data,
            "document_tool",
            app.lang("detail_document"),
            padx=(0, app.theme.padx),
        )

        self.make_combobux(
            widgets, data, "document_tool", self.yes_no_items(), width=self.width_2
        )

    def add_clipboard(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets,
            data,
            "clipboard_tool",
            app.lang("detail_clipboard"),
            padx=(0, app.theme.padx),
        )

        self.make_combobux(
            widgets, data, "clipboard_tool", self.yes_no_items(), width=self.width_2
        )

    def add_stream(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets, data, "stream", app.lang("detail_stream"), padx=(0, app.theme.padx)
        )

        self.make_combobux(
            widgets, data, "stream", self.yes_no_items(), width=self.width_2
        )

    def add_temperature(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "temperature", app.lang("detail_temperature"))
        self.make_entry(widgets, data, "temperature")

    def add_seed(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "seed", app.lang("detail_seed"))
        self.make_entry(widgets, data, "seed")

    def add_items(self) -> None:
        from .framedata import FrameData
        from .widgets import widgets

        # Details 1 Items
        data = FrameData(widgets.scroller_details_1)
        self.add_users(widgets, data)
        self.add_history(widgets, data)
        self.add_max_tokens(widgets, data)
        self.add_temperature(widgets, data)
        self.add_seed(widgets, data)

        # Details 2 Items
        data = FrameData(widgets.scroller_details_2)
        self.add_stream(widgets, data)
        self.add_search(widgets, data)
        self.add_image(widgets, data)
        self.add_memory(widgets, data)
        self.add_document(widgets, data)
        self.add_clipboard(widgets, data)


details = Details()
