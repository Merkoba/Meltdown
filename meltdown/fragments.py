from __future__ import annotations

# Standard
import re

# Modules
from .config import config


class Fragments:
    def __init__(self) -> None:
        self.tag_start = "[["
        self.tag_end = "]]"

    def parse_fragments(self) -> dict[str, str]:
        fragment_dict: dict[str, str] = {}
        fragments = config.get_auto("fragments")

        if not fragments:
            return fragment_dict

        lines = fragments.split("\n")
        current_key = None
        current_value: list[str] = []

        for line in lines:
            if line.startswith(self.tag_start) and line.endswith(self.tag_end):
                if current_key:
                    fragment_dict[current_key] = "\n".join(current_value).strip()

                current_key = line[len(self.tag_start) : -len(self.tag_end)].strip()
                current_value = []
            elif current_key:
                current_value.append(line)

        if current_key:
            fragment_dict[current_key] = "\n".join(current_value).strip()

        return fragment_dict

    def get_fragments(self, text: str) -> list[str]:
        fragment_dict = self.parse_fragments()
        matches = re.findall(r"\[\[([a-zA-Z0-9_]+)\]\]", text)
        return [fragment_dict[match] for match in matches if match in fragment_dict]

    def replace(self, text: str) -> str:
        fragment_dict = self.parse_fragments()

        for key, value in fragment_dict.items():
            text = text.replace(f"{self.tag_start}{key}{self.tag_end}", value)

        return text


fragments = Fragments()
