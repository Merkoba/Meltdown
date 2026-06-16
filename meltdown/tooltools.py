from __future__ import annotations

# Modules
from .config import config


class ToolTools:
    def __init__(self) -> None:
        self.value_enabled = "yes"
        self.disabled = "no"

    def enable_all(self) -> None:
        for key in config.tools:
            config.set(key, self.value_enabled)

    def disable_all(self) -> None:
        for key in config.tools:
            config.set(key, self.disabled)

    def enable(self, what: str) -> None:
        config.set(f"{what}_tool", self.value_enabled)

    def disable(self, what: str) -> None:
        config.set(f"{what}_tool", self.disabled)

    def toggle(self, what: str) -> None:
        key = f"{what}_tool"

        if config.get(key):
            config.set(key, self.disabled)
        else:
            config.set(key, self.value_enabled)


tooltools = ToolTools()
