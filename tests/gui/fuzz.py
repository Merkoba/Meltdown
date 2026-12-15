"""Render hostile markdown and run every command that is safe to run."""

from __future__ import annotations

# Standard
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from harness import Harness, prepare

prepare(["--quiet"])
harness = Harness()
wait = harness.wait
guarded = harness.guarded

SAMPLES = [
    "# Title\n\nSome **bold** and *italic* and `code` and _under_ and __dunder__ text.\n\n- one\n- two\n  - nested\n\n1. a\n2. b\n\n---\n\n> quote\n",
    "| a | b | c |\n|---|:-:|--:|\n| 1 | 2 | 3 |\n| x | **y** | `z` |\n",
    "| broken | table\n|---|\n| 1 | 2 | 3 | 4 |\n||||\n| |\n|\n",
    "|||\n|-|-|\n",
    "| only header |\n",
    "```python\ndef f():\n    return 1\n```\n\n```\nno lang\n```\n\n````md\n```inner```\n````\n\n```unclosed\nabc",
    "```:weird %lang```\n\n``` ```\n\n``````\n",
    "<think>\nthinking **here**\n</think>\n\nAnswer with emoji 🫠🧠 and 日本語 and tabs\there.",
    "<think>unclosed thought",
    "Links: https://example.com/a?b=c, www.test.org [label](https://x.y/z) [bad]( ) a@b.co /etc/hosts ~/file.txt /about",
    "%@prompt text%@Label%@ $$/tmp/x.txt$$File$$ $^/about$^Cmd$^ @$name@$Script@$ %@unclosed",
    '$^$^$^ %@%@%@ $$$$$$ @$@$@$ **** ____ ```` "" ``',
    "x" * 5000 + " " + "_a " * 800,
    "\n\n\n   \n\t\n",
    "1) one\n2) two\n\n* star\n* list\n\n- [ ] task\n- [x] done\n\n#NoSpace\n####### seven\n# \n",
    "Text\n| a | b |\n|---|---|\n| 1 | 2 |\nmore text right after\n```\ncode\n```\n| c |\n|---|\n",
    "​​ \x00 \x07 ﻿ 𝔘𝔫𝔦𝔠𝔬𝔡𝔢 é",
]

# These exit, upload, open pickers or programs, or start a real model request.
# The events scenario runs them with all of that intercepted.
SKIP = set(
    """
    exit upload uploadfull uploadmarkdown uploadraw uploadjson uploadtext program
    notify signal browse loadsession savesession saveconfig loadconfig opentext
    openjson openmarkdown lastlog pdf describe explain newexplain random help
    summarize metacmds metargs image makescript locket repeat repeatclean
    repeatfull prompt promptforce submit stream search openscript script
    commandoc argumentdoc keyboardoc closeall cancelexit sleep fresh type
    like dislike
    """.split()
)

ARGS = {
    "tab": "1",
    "find": "code",
    "findall": "bold",
    "findallprev": "bold",
    "filter": "a",
    "rename": "Renamed",
    "font": "14",
    "fontfamily": "monospace",
    "theme": "blue",
    "setvar": "x 1",
    "readvar": "x",
    "unsetvar": "x",
    "setalias": "zz /top",
    "readalias": "zz",
    "unsetalias": "zz",
    "say": "hello **there**",
    "print": "printed",
    "rawprint": "raw",
    "arg": "delay",
    "config": "history 2",
    "toggleframe": "top",
    "showframe": "top",
    "hideframe": "details_1",
    "resize": "900x700",
    "model": "gen",
    "addmodel": "Generator",
    "next": "later",
    "delete": "1",
    "copyitem": "last",
    "selectitem": "last",
    "use": "last",
    "info": "last",
    "new": "Fresh",
}


def render_samples() -> None:
    from meltdown.app import app
    from meltdown.display import display

    tab_id = display.current_tab

    for index in range(len(SAMPLES)):
        harness.current = f"render sample {index}"
        harness.fill(tab_id, SAMPLES[index : index + 1])
        wait(150)

    harness.current = "replay"
    tabconvo = display.get_tab_convo(tab_id)

    if tabconvo:
        tabconvo.convo.print(replay=True)

    wait(300)
    harness.current = "streaming format"
    display.prompt("ai", "", tab_id=tab_id)

    # Feed the text in small pieces, formatting as a real stream would
    for sample in SAMPLES:
        for start in range(0, min(len(sample), 600), 7):
            display.insert(sample[start : start + 7], tab_id=tab_id)
            display.format_streaming(tab_id)

        app.root.update()

    display.format_text(tab_id, mode="all", force=True)
    wait(300)
    harness.current = "resize"

    for geometry in ("400x300", "1200x850", "900x700"):
        app.root.geometry(geometry)
        wait(700)


def run_commands(names: list[str], label: str) -> None:
    from meltdown.commands import commands

    for name in names:
        harness.ensure_content(SAMPLES, minimum=3)
        argument = ARGS.get(name)
        guarded(f"{label} {name}", lambda n=name, a=argument: commands.run(n, a))
        wait(110)
        harness.cleanup()
        wait(40)


def use_widgets() -> None:
    from meltdown.display import display

    tab_id = display.make_tab("widgets")
    harness.fill(tab_id, SAMPLES)
    wait(800)
    tab = display.get_tab(tab_id)

    if not tab:
        return

    output = tab.get_output()
    output.prune_widgets()
    counts = f"snippets={len(output.snippets)} tables={len(output.table_widgets)}"
    harness.check("embedded widgets rendered", output.snippets, counts)

    for table in list(output.table_widgets.values()):
        for column in range(4):
            guarded(f"table sort {column}", lambda c=column: table.sort_by_col(c))

        guarded("table copy json", table.copy_json)
        guarded("table copy tsv", table.copy_tsv)
        guarded("table selection", table.get_selected_text)
        guarded("table size", table.update_size)
        guarded("table theme", table.update_theme)
        guarded("table font", table.update_font)

    for snippet in list(output.snippets):
        guarded("snippet copy", snippet.copy_all)
        guarded("snippet select", snippet.select_all)
        guarded("snippet selection", snippet.get_selected_text)
        guarded("snippet deselect", snippet.deselect_all)
        guarded("snippet size", snippet.update_size)
        guarded("snippet font", snippet.update_font)
        guarded("snippet variable", snippet.use_variable)

    wait(300)
    find = tab.get_find()

    # The third one is not a valid regular expression
    for query in ("code", "/[a-z]+/", "/(/", "zzzznotfound", "1"):
        harness.current = f"find {query}"
        find.show(query=query)

        for _ in range(12):
            find.find_next()

        for _ in range(5):
            find.find_next(reverse=True)

        find.hide()

    wait(300)


def steps() -> None:
    from meltdown.session import session
    from meltdown.commands import commands

    harness.use_generator()
    render_samples()
    names = [name for name in commands.commands if name not in SKIP]
    print(f"running {len(names)} commands twice", flush=True)
    run_commands(names, "cmd")

    # A second time backwards, so each command meets a different state
    run_commands(list(reversed(names)), "cmd-reverse")

    use_widgets()
    harness.current = "save"
    session.do_save()


harness.run(steps)
