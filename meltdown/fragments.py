from __future__ import annotations

# Standard
import re

# Modules
from .args import args
from .utils import utils
from .config import config


class Fragments:
    def parse_fragments(self) -> dict[str, dict[str, str]]:
        fragments = config.get_auto("fragments")
        return utils.parse_section(fragments)

    def get_fragments(self, text: str) -> list[str]:
        fragment_dict = self.parse_fragments()
        start = re.escape(args.fragment_start)
        end = re.escape(args.fragment_end)
        matches = re.findall(rf"{start}(.+?){end}", text)

        return [
            fragment_dict[match]["value"] for match in matches if match in fragment_dict
        ]

    def replace(self, text: str) -> str:
        fragment_dict = self.parse_fragments()

        for key, value in fragment_dict.items():
            s = f"{args.fragment_start}{key}{args.fragment_end}"
            text = text.replace(s, value["value"])

        return text


fragments = Fragments()
