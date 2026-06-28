from __future__ import annotations

# Standard
import json
from typing import Any

# Modules
from .paths import paths
from .files import files


class DataManager:
    def __init__(self) -> None:
        pass

    def get(self) -> Any:
        if not paths.data.exists():
            with paths.data.open("w", encoding="utf-8") as file:
                json.dump({}, file)

        return files.load(paths.data)

    def save(self, data: dict[str, Any]) -> None:
        files.save(paths.data, data)


datamanager = DataManager()
