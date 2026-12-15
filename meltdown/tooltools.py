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

    def get_key(self, what: str) -> str:
        """Return the config key of a tool, or an empty string if there is no such tool."""
        key = f"{what.strip().lower()}_tool"
        return key if key in config.tools else ""

    def enable(self, what: str) -> None:
        key = self.get_key(what)

        if key:
            config.set(key, self.value_enabled)

    def disable(self, what: str) -> None:
        key = self.get_key(what)

        if key:
            config.set(key, self.disabled)

    def toggle(self, what: str) -> None:
        key = self.get_key(what)

        if not key:
            return

        # The value is "yes" or "no", both are truthy strings
        if config.get(key) == self.value_enabled:
            config.set(key, self.disabled)
        else:
            config.set(key, self.value_enabled)


tooltools = ToolTools()
