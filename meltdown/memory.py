from __future__ import annotations

# Standard
from typing import Any


class Memory:
    def __init__(self) -> None:
        self.last_log = ""
        self.last_program = ""
        self.last_config = ""
        self.last_session = ""
        self.last_pdf = ""

    def load(self) -> None:
        from .paths import paths
        from .files import files

        try:
            mem = files.load(paths.memory)
        except Exception:
            return

        if not isinstance(mem, dict):
            return

        for key, value in mem.items():
            # Only known string fields, the file must not replace methods
            if key.startswith("last_") and hasattr(self, key):
                if isinstance(value, str):
                    setattr(self, key, value)

    def save(self) -> None:
        from .paths import paths
        from .files import files

        mem = {
            key: value
            for key, value in self.__dict__.items()
            if key.startswith("last_")
        }

        files.save(paths.memory, mem)

    def set_value(self, key: str, value: Any) -> None:
        if getattr(self, key, None) == value:
            return

        setattr(self, key, value)
        self.save()


memory = Memory()
