from __future__ import annotations

# Standard
import random
from typing import Any
from pathlib import Path

# Modules
from .app import app
from .args import args
from .utils import utils
from .config import config


class Characters:
    def __init__(self) -> None:
        self.tag_start = "[["
        self.tag_end = "]]"

    def parse_characters(self, characters: str = "") -> dict[str, dict[str, str]]:
        characters = characters or config.characters
        return utils.parse_section(characters)

    def replace(self, text: str) -> str:
        character_dict = self.parse_characters()

        for key, value in character_dict.items():
            text = text.replace(f"{self.tag_start}{key}{self.tag_end}", value["value"])

        return text

    def get_portrait(self, name, characters: str = "") -> Path | str | None:
        char_dict = self.parse_characters(characters)

        for key, val in char_dict.items():
            if key.lower() == name.lower():
                choices = []

                for oline in val["value"].splitlines():
                    line = oline.strip()

                    if not line:
                        continue

                    if line.startswith(("http://", "https://")):
                        choices.append(line)
                        continue

                    try:
                        p = Path(line).expanduser()

                        if p.is_file():
                            choices.append(p)
                        elif p.is_dir():
                            choices.extend(
                                f
                                for f in p.iterdir()
                                if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png")
                            )
                    except Exception:
                        pass

                if choices:
                    return random.choice(choices)

                break

        return None

    def show_portrait(self, name, portrait: Any | Path | str | None = None) -> None:
        if not portrait:
            return

        if hasattr(self, "auto_portrait_id") and self.auto_portrait_id:
            app.root.after_cancel(self.auto_portrait_id)
            self.auto_portrait_id = None

        app.hide_corner_image()
        app.show_corner_image(portrait)
        d = args.auto_portrait_delay

        if d:
            self.auto_portrait_id = app.root.after(d, lambda: app.hide_corner_image())

    def get_avatar(self, value: str, characters: str = "") -> str | None:
        extra = self.parse_characters(characters)
        extra_lower = {k.lower(): k for k in extra}
        value_lower = value.lower()

        if value_lower in extra_lower:
            original_key = extra_lower[value_lower]

            if extra[original_key].get("extra"):
                return extra[original_key]["extra"]

        return None


characters = Characters()
