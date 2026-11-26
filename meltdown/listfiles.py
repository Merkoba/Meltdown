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

    def list_dir(
        self,
        directory: Path,
        title: str,
        query: str | None = None,
        extensions: list[str] | None = None,
        max_depth: int | None = None,
        files_override: list[Path] | None = None,
    ) -> None:
        if not directory.exists():
            display.print(f"Directory not found: {directory}")
            return

        display.print(f"List of {title}\n{directory}\n", do_format=True)
        items: list[str] = []
        files: list[Path] = []

        if files_override is not None:
            files = list(files_override)
        else:
            for i in directory.rglob("*"):
                if not i.is_file():
                    continue

                if max_depth is not None:
                    if len(i.relative_to(directory).parts) > max_depth + 1:
                        continue

                if extensions is not None:
                    if i.suffix.lstrip(".") not in extensions:
                        continue

                files.append(i)

        if query:
            query = query.lower()
            files = [i for i in files if query in str(i.relative_to(directory)).lower()]

        files.sort(key=lambda x: x.stat().st_mtime, reverse=(args.list_sort == "desc"))

        for item in files:
            size = item.stat().st_size / 1024

            items.append(
                utils.make_filelink(str(item), str(item.relative_to(directory)))
                + f" - {size:.1f} KB"
            )

        if items:
            display.print("\n".join(items), do_format=True)
        else:
            display.print("No files found.")

    def list_scripts(self, query: str | None = None) -> None:
        from .scripts import scripts

        self.list_dir(
            paths.scripts,
            "Scripts (User)",
            query,
            files_override=scripts.scan_script_files(paths.scripts),
        )

        local_dir = Path(".scripts")

        if local_dir.exists() and local_dir.is_dir():
            self.list_dir(
                local_dir,
                "Scripts (Local)",
                query,
                files_override=scripts.scan_script_files(local_dir),
            )

        default_dir = Path(app.here, "scripts")

        self.list_dir(
            default_dir,
            "Scripts (Default)",
            query,
            files_override=scripts.scan_script_files(default_dir),
        )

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
