from __future__ import annotations

# Standard
import argparse
from typing import Any


class ArgParser:
    def __init__(self, manifest: dict[str, Any], argdefs: dict[str, Any]):
        parser = argparse.ArgumentParser(description=manifest["title"])
        argdefs["string_arg"] = {"nargs": "*"}

        for key in argdefs:
            item = argdefs[key]

            if key == "string_arg":
                name = key
            else:
                name = self.under_to_dash(key)
                name = f"--{name}"

            tail = {key: value for key, value in item.items() if value is not None}
            parser.add_argument(name, **tail)

        self.parser = parser
        self.args = parser.parse_args()
        self.obj: Any

    def string_arg(self) -> str:
        return " ".join(self.args.string_arg)

    def get_value(
        self, attr: str, key: str | None = None, no_strip: bool = False
    ) -> None:
        value = getattr(self.args, attr)

        if value is not None:
            if not no_strip:
                if isinstance(value, str):
                    value = value.strip()

            obj = key if key else attr
            self.set(obj, value)

    def set(self, attr: str, value: Any) -> None:
        setattr(self.obj, attr, value)

    def under_to_dash(self, s: str) -> str:
        return s.replace("_", "-")
