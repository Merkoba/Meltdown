from __future__ import annotations

# Standard
import re
from typing import Any

# Modules
from .args import args
from .config import config


class Fragments:
    def parse_fragments(self) -> dict[str, str]:
        fragment_dict = {}

        if not config.fragments:
            return fragment_dict

        lines = config.fragments.split("\n")
        current_key = None
        current_value = []

        for line in lines:
            if line.startswith("#"):
                if current_key:
                    fragment_dict[current_key] = "\n".join(current_value).strip()

                current_key = line[1:].strip()
                current_value = []
            else:
                if current_key:
                    current_value.append(line)

        if current_key:
            fragment_dict[current_key] = "\n".join(current_value).strip()

        return fragment_dict

    def get_fragments(self, text: str) -> list[str]:
        found_values = []
        fragment_dict = self.parse_fragments()
        matches = re.findall(r"\[\[([a-zA-Z0-9_]+)\]\]", text)

        for match in matches:
            if match in fragment_dict:
                found_values.append(fragment_dict[match])

        return found_values


fragments = Fragments()