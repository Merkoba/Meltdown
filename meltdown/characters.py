from __future__ import annotations

# Standard
from pathlib import Path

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

    def get_portrait(self, name) -> Path | str | None:
        char_dict = self.parse_characters()

        for key, val in char_dict.items():
            if key.lower() == name.lower():
                for oline in val["value"].splitlines():
                    line = oline.strip()

                    if not line:
                        continue

                    if line.startswith(("http://", "https://")):
                        return line

                    try:
                        p = Path(line).expanduser()

                        if p.is_file():
                            return p
                    except Exception:
                        pass

                break

        return None


characters = Characters()
