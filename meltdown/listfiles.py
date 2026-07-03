from __future__ import annotations

# Standard
from pathlib import Path

# Modules
from .app import app
from .args import args
from .utils import utils
from .paths import paths
from .display import display


class ListFiles:
    def __init__(self) -> None:
        pass

    def list_dir(self, directory: Path, title: str, query: str | None = None) -> None:
        if not directory.exists():
            display.print(f"Directory not found: {directory}")
            return

        display.print(f"List of {title}\n{directory}\n", do_format=True)
        items: list[str] = []
        files = [i for i in directory.iterdir() if i.is_file()]

        if query:
            query = query.lower()
            files = [i for i in files if query in i.name.lower()]

        files.sort(key=lambda x: x.stat().st_mtime, reverse=(args.list_sort == "desc"))

        for item in files:
            size = item.stat().st_size / 1024

            items.append(
                utils.make_filelink(str(item), item.name) + f" - {size:.1f} KB"
            )

        if items:
            display.print("\n".join(items), do_format=True)
        else:
            display.print("No files found.")

    def list_scripts(self, query: str | None = None) -> None:
        self.list_dir(paths.scripts, "Scripts (User)", query)
        self.list_dir(Path(app.here, "scripts"), "Scripts (Default)", query)

    def list_images(self, query: str | None = None) -> None:
        self.list_dir(paths.images, "Images", query)

    def list_documents(self, query: str | None = None) -> None:
        self.list_dir(paths.documents, "Documents", query)

    def list_stash(self, query: str | None = None) -> None:
        self.list_dir(paths.stash, "Stash", query)

    def list_logs(self, query: str | None = None) -> None:
        self.list_dir(paths.logs, "Logs", query)

    def list_configs(self, query: str | None = None) -> None:
        self.list_dir(paths.configs, "Configs", query)

    def list_sessions(self, query: str | None = None) -> None:
        self.list_dir(paths.sessions, "Sessions", query)


listfiles = ListFiles()
