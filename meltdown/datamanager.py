from __future__ import annotations

# Standard
from typing import Any

# Modules
from .paths import paths
from .files import files


class DataManager:
    def __init__(self) -> None:
        pass

    def get(self) -> Any:
        """Load the data file, falling back to an empty dict if it can't be used."""

        if not paths.data.exists():
            return {}

        # A damaged file must not break every feature that stores data here
        try:
            data = files.load(paths.data)
        except Exception:
            files.backup_broken(paths.data)
            return {}

        if not isinstance(data, dict):
            return {}

        return data

    def save(self, data: dict[str, Any]) -> None:
        files.save(paths.data, data)


datamanager = DataManager()
