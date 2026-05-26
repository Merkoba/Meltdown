from __future__ import annotations

# Standard
from typing import TYPE_CHECKING

# Modules
from .app import app
from .tooltips import ToolTip
from .tips import tips
from .widgetutils import widgetutils


if TYPE_CHECKING:
    from .widgets import Widgets
    from .framedata import FrameData


class Details:
    def __init__(self) -> None:
        self.width_1 = 10
        self.width_2 = 7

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
        ToolTip(label_wid, tips[key])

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
        ToolTip(entry_wid, tips[key])

    def make_combobox(
        self,
        widgets: Widgets,
        data: FrameData,
        key: str,
        values: list[str],
        width: int | None = None,
    ) -> None:
        width = width or 15
        combo_wid = widgetutils.make_combobox(data, values=values, width=width)
        setattr(widgets, key, combo_wid)
        ToolTip(combo_wid, tips[key])

    def add_users(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "user", "User", padx=(0, app.theme.padx))
        self.make_entry(widgets, data, "avatar_user", width=4)
        self.make_entry(widgets, data, "name_user", width=self.width_1)

        self.make_label(widgets, data, "ai", "AI")
        self.make_entry(widgets, data, "avatar_ai", width=4)
        self.make_entry(widgets, data, "name_ai", width=self.width_1)

    def add_history(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "history", "History")
        self.make_entry(widgets, data, "history")

    def add_context(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "context", "Context")
        self.make_entry(widgets, data, "context")

    def add_max_tokens(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "max_tokens", "Tokens")
        self.make_entry(widgets, data, "max_tokens")

    def add_threads(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "threads", "Threads")
        self.make_entry(widgets, data, "threads")

    def add_gpu_layers(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "gpu_layers", "GPU")
        self.make_entry(widgets, data, "gpu_layers")

    def add_search(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets, data, "search_tool", "Search", padx=(0, app.theme.padx)
        )

        self.make_combobox(
            widgets, data, "search_tool", ["yes", "no"], width=self.width_2
        )

    def add_image(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "image_tool", "Image", padx=(0, app.theme.padx))

        self.make_combobox(
            widgets, data, "image_tool", ["yes", "no"], width=self.width_2
        )

    def add_memory(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets, data, "memory_tool", "Memory", padx=(0, app.theme.padx)
        )

        self.make_combobox(
            widgets, data, "memory_tool", ["yes", "no"], width=self.width_2
        )

    def add_document(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(
            widgets, data, "document_tool", "Document", padx=(0, app.theme.padx)
        )

        self.make_combobox(
            widgets, data, "document_tool", ["yes", "no"], width=self.width_2
        )

    def add_stream(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "stream", "Stream", padx=(0, app.theme.padx))
        self.make_combobox(widgets, data, "stream", ["yes", "no"], width=self.width_2)

    def add_format(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "format", "Format")
        values = ["auto"]
        self.make_combobox(widgets, data, "format", values, width=13)

    def add_temperature(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "temperature", "Temp")
        self.make_entry(widgets, data, "temperature")

    def add_seed(self, widgets: Widgets, data: FrameData) -> None:
        self.make_label(widgets, data, "seed", "Seed")
        self.make_entry(widgets, data, "seed")

    def add_items(self) -> None:
        from .framedata import FrameData
        from .widgets import widgets

        # Details 1 Items
        data = FrameData(widgets.scroller_details_1)
        self.add_users(widgets, data)
        self.add_history(widgets, data)
        self.add_context(widgets, data)
        self.add_max_tokens(widgets, data)
        self.add_temperature(widgets, data)

        # Details 2 Items
        data = FrameData(widgets.scroller_details_2)
        self.add_stream(widgets, data)
        self.add_search(widgets, data)
        self.add_image(widgets, data)
        self.add_memory(widgets, data)
        self.add_document(widgets, data)
        self.add_format(widgets, data)
        self.add_seed(widgets, data)
        self.add_threads(widgets, data)
        self.add_gpu_layers(widgets, data)


details = Details()
