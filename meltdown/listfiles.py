from __future__ import annotations

# Standard
from pathlib import Path

# Modules
from .paths import paths
from .display import display
from .app import app


class ListFiles:
    def __init__(self) -> None:
        pass

    def list_dir(self, directory: Path, title: str) -> None:
        if not directory.exists():
            display.print(f"Directory not found: {directory}")
            return

        display.print(f"List of {title}\n{directory}\n", do_format=True)
        items: list[str] = []
        files = [i for i in directory.iterdir() if i.is_file()]
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        for item in files:
            size = item.stat().st_size / 1024
            items.append(f"{item.name} - {size:.1f} KB")

        if items:
            display.print("\n".join(items))
        else:
            display.print("No files found.")

    def list_scripts(self) -> None:
        self.list_dir(paths.scripts, "Scripts (User)")
        self.list_dir(Path(app.here, "scripts"), "Scripts (Default)")

    def list_images(self) -> None:
        self.list_dir(paths.images, "Images")

    def list_documents(self) -> None:
        self.list_dir(paths.documents, "Documents")

    def list_stash(self) -> None:
        self.list_dir(paths.stash, "Stash")

    def list_logs(self) -> None:
        self.list_dir(paths.logs, "Logs")

    def list_configs(self) -> None:
        self.list_dir(paths.configs, "Configs")

    def list_sessions(self) -> None:
        self.list_dir(paths.sessions, "Sessions")


listfiles = ListFiles()
