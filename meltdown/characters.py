from __future__ import annotations

# Standard
import re

# Modules
from .config import config


class Characters:
    def __init__(self) -> None:
        self.tag_start = "[["
        self.tag_end = "]]"

    def parse_characters(self) -> dict[str, str]:
        character_dict: dict[str, str] = {}
        characters = config.get_auto("characters")

        if not characters:
            return character_dict

        lines = characters.split("\n")
        current_key = None
        current_value: list[str] = []

        for line in lines:
            if line.startswith(self.tag_start) and line.endswith(self.tag_end):
                if current_key:
                    character_dict[current_key] = "\n".join(current_value).strip()

                current_key = line[len(self.tag_start) : -len(self.tag_end)].strip()
                current_value = []
            elif current_key:
                current_value.append(line)

        if current_key:
            character_dict[current_key] = "\n".join(current_value).strip()

        return character_dict

    def get_character(self, text: str) -> str:
        character_dict = self.parse_characters()
        matches = re.findall(r"\[\[([a-zA-Z0-9_]+)\]\]", text)
        chars = [character_dict[match] for match in matches if match in character_dict]
        return chars[0] if chars else ""

    def replace(self, text: str) -> str:
        character_dict = self.parse_characters()

        for key, value in character_dict.items():
            text = text.replace(f"{self.tag_start}{key}{self.tag_end}", value)

        return text


characters = Characters()
