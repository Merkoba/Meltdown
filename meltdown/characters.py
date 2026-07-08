from __future__ import annotations

# Modules
from .utils import utils
from .config import config


class Characters:
    def __init__(self) -> None:
        self.tag_start = "[["
        self.tag_end = "]]"

    def parse_characters(self) -> dict[str, dict[str, str]]:
        characters = config.get_auto("characters")
        return utils.parse_section(characters)

    def replace(self, text: str) -> str:
        character_dict = self.parse_characters()

        for key, value in character_dict.items():
            text = text.replace(f"{self.tag_start}{key}{self.tag_end}", value["value"])

        return text


characters = Characters()
