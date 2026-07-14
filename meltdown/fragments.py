from __future__ import annotations

# Standard
import re

# Modules
from .utils import utils
from .config import config


class Fragments:
    def __init__(self) -> None:
        self.tag_start = "{{"
        self.tag_end = "}}"

    def parse_fragments(self) -> dict[str, dict[str, str]]:
        fragments = config.get_auto("fragments")
        return utils.parse_section(fragments)

    def get_fragments(self, text: str) -> list[str]:
        fragment_dict = self.parse_fragments()
        matches = re.findall(r"\{\{([a-zA-Z0-9_]+)\}\}", text)

        return [
            fragment_dict[match]["value"] for match in matches if match in fragment_dict
        ]

    def replace(self, text: str) -> str:
        fragment_dict = self.parse_fragments()

        for key, value in fragment_dict.items():
            text = text.replace(f"{self.tag_start}{key}{self.tag_end}", value["value"])

        return text


fragments = Fragments()
