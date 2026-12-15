"""Startup with damaged data files and a custom command prefix."""

from __future__ import annotations

# Standard
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from harness import Harness, prepare

base = prepare(["--command-prefix", "!"])
data_dir = base / "data" / "meltdown" / "guitest"
config_dir = base / "config" / "meltdown" / "guitest"
data_dir.mkdir(parents=True, exist_ok=True)
config_dir.mkdir(parents=True, exist_ok=True)

# Every one of these is broken or has the wrong shape
damaged = {
    data_dir / "session.json": "{broken",
    data_dir / "data.json": "[1,2",
    data_dir / "commands.json": "[]",
    data_dir / "autocomplete.json": '{"a":1}',
    data_dir / "inputs.json": '"x"',
    config_dir / "config.json": '{"history":"abc","name_ai":"Bob"',
}

for path, text in damaged.items():
    path.write_text(text, encoding="utf-8")

harness = Harness()
check = harness.check


def steps() -> None:
    from meltdown.app import app
    from meltdown.args import args
    from meltdown.files import files
    from meltdown.paths import paths
    from meltdown.config import config
    from meltdown.display import display
    from meltdown.commands import commands
    from meltdown.inputcontrol import inputcontrol

    check("starts with damaged files", display.num_tabs() >= 1)
    check("config falls back to defaults", config.history == 3)
    check("autocomplete reset", inputcontrol.autocomplete == [])
    check("recent inputs reset", files.get_list("inputs") == [])
    kept = sorted(path.name for path in paths.session.parent.glob("*.broken"))
    check("broken data kept aside", "session.json.broken" in kept, repr(kept))
    check("broken config kept aside", (config_dir / "config.json.broken").exists())
    check("prefix reaches function keys", args.f1 == "!help", args.f1)
    check("prefix reaches gestures", args.gestures_left == "!left")
    check("prefix reaches intro links", "!about" in "".join(app.intro))
    commands.exec("!next hello")
    harness.wait(500)
    data = paths.data.read_text(encoding="utf-8")
    check("data file rewritten", "hello" in data)


harness.run(steps)
