from __future__ import annotations

from .inputcontrol import inputcontrol
from .paths import paths
from .files import files


class Next:
    def __init__(self) -> None:
        self.items: list[str] = []
        self.load()

    def load(self) -> None:
        try:
            data = files.load(paths.data)
            self.items = data.get("next_items", [])
        except Exception:
            pass

    def save(self) -> None:
        try:
            data = files.load(paths.data)
            data = {}
        except Exception:
            data = {}

        data["next_items"] = self.items
        files.save(paths.data, data)

    def action(self, text: str | None) -> None:
        if text:
            self.add(text)
        else:
            self.use()

    def add(self, text: str) -> None:
        self.items.append(text)
        self.save()

    def use(self) -> None:
        if self.items:
            item = self.items.pop(0)
            self.save()
            inputcontrol.set(item)


next_fns = Next()
