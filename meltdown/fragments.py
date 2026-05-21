from __future__ import annotations

# Standard
import re

# Modules
from .config import config


class Fragments:
    def parse_fragments(self) -> dict[str, str]:
        fragment_dict: dict[str, str] = {}

        if not config.fragments:
            return fragment_dict

        lines = config.fragments.split("\n")
        current_key = None
        current_value: list[str] = []

        for line in lines:
            if line.startswith("[[") and line.endswith("]]"):
                if current_key:
                    fragment_dict[current_key] = "\n".join(current_value).strip()

                current_key = line[1:].strip()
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


fragments = Fragments()
