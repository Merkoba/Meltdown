from __future__ import annotations

# Standard
from pathlib import Path

# Libraries
import appdirs  # type: ignore

# Modules
from .app import app
from .args import args
from .utils import utils


class Paths:
    def __init__(self) -> None:
        self.config: Path
        self.models: Path
        self.inputs: Path
        self.systems: Path
        self.files: Path
        self.avatar_user: Path
        self.avatar_ai: Path
        self.name_user: Path
        self.name_ai: Path
        self.session: Path
        self.commands: Path
        self.autocomplete: Path
        self.memory: Path
        self.configs: Path
        self.sessions: Path
        self.logs: Path
        self.openai_key: Path
        self.google_key: Path
        self.anthropic_key: Path
        self.moonshot_key: Path
        self.openrouter_key: Path
        self.errors: Path
        self.nouns: Path
        self.memories: Path
        self.images: Path
        self.documents: Path
        self.scripts: Path
        self.stash: Path
        self.custom_keys: Path
        self.data: Path
        self.keys: Path

    def error(self, what: str) -> None:
        utils.msg(f"Error: Can't find or create the '{what}' directory.")

    def setup(self) -> bool:
        program = app.manifest["program"]
        location = Path(program, args.profile)

        try:
            if args.media_dir:
                self.media_dir = Path(args.media_dir)
            else:
                home_dir = app.manifest["program"]
                self.media_dir = Path(Path.home(), home_dir)

            self.media_dir.mkdir(parents=True, exist_ok=True)
        except:
            self.error("media")
            return False

        # Config

        try:
            if args.config_dir:
                config_dir = Path(args.config_dir)
            else:
                config_dir = Path(appdirs.user_config_dir())

            config_dir.mkdir(parents=True, exist_ok=True)
            self.config_dir = Path(config_dir, location)
            self.config_dir.mkdir(parents=True, exist_ok=True)
            self.config = Path(self.config_dir, "config.json")
            self.configs = Path(self.config_dir, "configs")
        except Exception:
            self.error("config")
            return False

        # Data

        try:
            if args.data_dir:
                data_dir = Path(args.data_dir)
            else:
                data_dir = Path(appdirs.user_data_dir())

            data_dir.mkdir(parents=True, exist_ok=True)
            self.data_dir = Path(data_dir, location)
            self.data_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            self.error("data")
            return False

        self.sessions = Path(self.data_dir, "sessions")
        self.inputs = Path(self.data_dir, "inputs.json")
        self.files = Path(self.data_dir, "files.json")
        self.avatar_user = Path(self.data_dir, "avatar_user.json")
        self.avatar_ai = Path(self.data_dir, "avatar_ai.json")
        self.name_user = Path(self.data_dir, "name_user.json")
        self.name_ai = Path(self.data_dir, "name_ai.json")
        self.session = Path(self.data_dir, "session.json")
        self.autocomplete = Path(self.data_dir, "autocomplete.json")
        self.commands = Path(self.data_dir, "commands.json")
        self.models = Path(self.data_dir, "models.json")
        self.systems = Path(self.data_dir, "systems.json")
        self.parameters = Path(self.data_dir, "parameters.json")
        self.fragments = Path(self.data_dir, "fragments.json")
        self.characters = Path(self.data_dir, "characters.json")
        self.memory = Path(self.data_dir, "memory.json")
        self.data = Path(self.data_dir, "data.json")
        self.memories = Path(self.data_dir, "memories")
        self.keys = Path(self.data_dir, "keys")
        self.openai_key = Path(self.keys, "openai_key.txt")
        self.google_key = Path(self.keys, "google_key.txt")
        self.anthropic_key = Path(self.keys, "anthropic_key.txt")
        self.moonshot_key = Path(self.keys, "moonshot_key.txt")
        self.openrouter_key = Path(self.keys, "openrouter_key.txt")
        self.custom_keys = Path(self.keys, "custom_keys")
        self.errors = Path(self.data_dir, "errors")

        if args.logs_dir:
            self.logs = Path(args.logs_dir)
        else:
            self.logs = Path(self.media_dir, "logs")

        self.logs.mkdir(parents=True, exist_ok=True)

        if args.images_dir:
            self.images = Path(args.images_dir)
        else:
            self.images = Path(self.media_dir, "images")

        self.images.mkdir(parents=True, exist_ok=True)

        if args.documents_dir:
            self.documents = Path(args.documents_dir)
        else:
            self.documents = Path(self.media_dir, "documents")

        self.documents.mkdir(parents=True, exist_ok=True)

        if args.scripts_dir:
            self.scripts = Path(args.scripts_dir)
        else:
            self.scripts = Path(self.media_dir, "scripts")

        self.scripts.mkdir(parents=True, exist_ok=True)

        if args.stash_dir:
            self.stash = Path(args.stash_dir)
        else:
            self.stash = Path(self.media_dir, "stash")

        self.stash.mkdir(parents=True, exist_ok=True)
        self.nouns = Path(app.here, "nouns.txt")
        return True


paths = Paths()
