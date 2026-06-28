from __future__ import annotations

from .inputcontrol import inputcontrol
from .paths import paths
from .files import files
from .datamanager import datamanager


class Next:
    def __init__(self) -> None:
        self.items: list[str] = []
        self.load()

    def load(self) -> None:
        data = datamanager.get()
        self.items = data.get("next_items", [])

    def save(self) -> None:
        data = datamanager.get()
        data["next_items"] = self.items
        datamanager.save(data)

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
