from __future__ import annotations

# Standard
import os
import json
from typing import Any
from pathlib import Path

# Modules
from .app import app
from .paths import paths
from .config import config
from .args import args
from .shared import shared


class Files:
    def __init__(self) -> None:
        self.models_list: list[str] = []
        self.inputs_list: list[str] = []
        self.systems_list: list[str] = []
        self.fragments_list: list[str] = []
        self.parameters_list: list[str] = []
        self.characters_list: list[str] = []
        self.files_list: list[str] = []
        self.avatar_user_list: list[str] = []
        self.avatar_ai_list: list[str] = []
        self.name_user_list: list[str] = []
        self.name_ai_list: list[str] = []

        self.models_loaded = False
        self.inputs_loaded = False
        self.systems_loaded = False
        self.fragments_loaded = False
        self.parameters_loaded = False
        self.characters_loaded = False
        self.files_loaded = False
        self.avatar_user_loaded = False
        self.avatar_ai_loaded = False
        self.name_user_loaded = False
        self.name_ai_loaded = False

    def save(self, path: Path, dictionary: Any) -> None:
        with path.open("w", encoding="utf-8") as file:
            json.dump(dictionary, file, indent=4)

    def load_list(self, key: str) -> None:
        path: Path = getattr(paths, key)

        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(exist_ok=True)

        name = f"{key}_list"

        try:
            items = self.load(path)
        except BaseException:
            items = []

            if hasattr(self, name):
                item = getattr(self, name)

                if item:
                    items.append(item)

        setattr(self, name, items)

    def add_model(self, text: str) -> None:
        self.add_to_list("models", text)

    def remove_model(self, text: str) -> None:
        self.remove_from_list("models", text)

    def add_input(self, text: str) -> None:
        self.add_to_list("inputs", text)

    def remove_input(self, text: str) -> None:
        self.remove_from_list("inputs", text)

    def add_system(self, text: str) -> None:
        if text == "auto":
            return

        if text == config.default_system:
            return

        self.add_to_list("systems", text)

    def remove_system(self, text: str) -> None:
        self.remove_from_list("systems", text)

    def add_fragments(self, text: str) -> None:
        if text == config.default_fragments:
            return

        self.add_to_list("fragments", text)

    def remove_fragments(self, text: str) -> None:
        self.remove_from_list("fragments", text)

    def add_characters(self, text: str) -> None:
        if text == config.default_characters:
            return

        self.add_to_list("characters", text)

    def remove_characters(self, text: str) -> None:
        self.remove_from_list("characters", text)

    def add_parameters(self, text: str) -> None:
        if text == config.default_parameters:
            return

        self.add_to_list("parameters", text)

    def remove_parameters(self, text: str) -> None:
        self.remove_from_list("parameters", text)

    def add_file(self, text: str) -> None:
        self.add_to_list("files", text)

    def remove_file(self, text: str) -> None:
        self.remove_from_list("files", text)

    def add_avatar_user(self, text: str) -> None:
        self.add_to_list("avatar_user", text)

    def remove_avatar_user(self, text: str) -> None:
        self.remove_from_list("avatar_user", text)

    def add_avatar_ai(self, text: str) -> None:
        self.add_to_list("avatar_ai", text)

    def remove_avatar_ai(self, text: str) -> None:
        self.remove_from_list("avatar_ai", text)

    def add_name_user(self, text: str) -> None:
        self.add_to_list("name_user", text)

    def remove_name_user(self, text: str) -> None:
        self.remove_from_list("name_user", text)

    def add_name_ai(self, text: str) -> None:
        self.add_to_list("name_ai", text)

    def remove_name_ai(self, text: str) -> None:
        self.remove_from_list("name_ai", text)

    def add_to_list(self, key: str, text: str) -> None:
        if not text:
            return

        if not isinstance(text, str):
            return

        text = text[: args.list_item_max_length]

        if not getattr(self, f"{key}_loaded"):
            self.load_list(key)

        name = f"{key}_list"
        items = getattr(self, name)

        if items and (items[0] == text):
            return

        new_items = [item for item in items if item != text]
        new_items.insert(0, text)
        new_items = new_items[: shared.max_file_list]
        setattr(self, name, new_items)
        path = getattr(paths, key)
        self.save(path, new_items)

    def remove_from_list(self, key: str, text: str) -> None:
        if not text:
            return

        if not getattr(self, f"{key}_loaded"):
            self.load_list(key)

        name = f"{key}_list"
        items = getattr(self, name)
        new_items = [item for item in items if item != text]
        setattr(self, name, new_items)
        path = getattr(paths, key)
        self.save(path, new_items)

    def get_list(self, what: str) -> list[str]:
        if not getattr(self, f"{what}_loaded"):
            self.load_list(what)

        lst = getattr(self, f"{what}_list")
        return lst or []

    def open_last_file(self) -> None:
        if self.files_list:
            file = self.files_list[0]
            app.open_generic(file)

    def load(self, path: Path) -> Any:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def read(self, path: Path) -> str:
        with path.open("r", encoding="utf-8") as file:
            return file.read().strip()

    def write(self, path: Path, text: str) -> None:
        with path.open("w", encoding="utf-8") as file:
            file.write(text)

    def write_atomic(self, path: Path, text: str) -> None:
        """Write to a temp file then rename, so a crash can't truncate the target."""
        tmp_path = path.with_name(f"{path.name}.tmp")

        with tmp_path.open("w", encoding="utf-8") as file:
            file.write(text)
            file.flush()
            os.fsync(file.fileno())

        tmp_path.replace(path)

    def clean_path(self, path: str) -> str:
        return path.replace("file://", "", 1)

    def full_name(self, name: str, ext: str = "json") -> str:
        if name.endswith(f".{ext}"):
            return name

        return f"{name}.{ext}"


files = Files()
