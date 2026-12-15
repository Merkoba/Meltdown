"""Themes, keyboard, mouse, menus and the commands that leave the app.

Program launches, file pickers, network requests and exit are all intercepted,
so the commands the fuzz scenario has to skip can run here too.
"""

from __future__ import annotations

# Standard
import sys
import shutil
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from harness import Harness, prepare

base = prepare(["--quiet"])
scripts_dir = base / "media" / "scripts"
scripts_dir.mkdir(parents=True, exist_ok=True)
shutil.copy(Path(__file__).parent / "fixtures" / "asktest.py", scripts_dir)
harness = Harness()
wait = harness.wait
guarded = harness.guarded
event = harness.event

TEXT = (
    "# Head\n\nSee https://example.com/x and [label](https://a.b/c) mail a@b.co "
    "path /etc/hosts and ~/f.txt.\n\n"
    "%@tell me more%@Prompt link%@ and %@/about%@Hidden cmd%@ and "
    "$$/tmp/zz.txt$$File link$$ and $^/top$^Cmd link$^ and $^/top$^/top$^ "
    "@$asktest@$Script link@$\n\n"
    "| a | b |\n|---|---|\n| 2 | x |\n| 1 | y |\n\n"
    "```python\nprint('hi')\n```\n\n<think>\nhmm\n</think>\n\n- one\n- two\n\n"
    '**bold** `code` "quoted words" done.'
)

TEXTS = [TEXT] * 3

LEAVING_COMMANDS = """
    upload uploadfull uploadmarkdown uploadraw uploadjson uploadtext program notify
    signal browse loadsession savesession saveconfig loadconfig opentext openjson
    openmarkdown lastlog describe explain newexplain random help summarize metacmds
    metargs image makescript locket repeat repeatclean repeatfull prompt
    promptforce submit stream search openscript script commandoc argumentdoc
    keyboardoc cancelexit sleep fresh type pdf like dislike exit
    """.split()

LEAVING_ARGS = {
    "program": "echo",
    "notify": "hi",
    "signal": "nope",
    "search": "cats",
    "script": "nosuchscript",
    "openscript": "nosuch",
    "image": "a cat",
    "locket": "nope q",
    "prompt": "hello there",
    "promptforce": "hello",
    "makescript": "make a thing",
    "type": "typed text",
    "sleep": "0.1",
    "commandoc": str(base / "commands.md"),
    "argumentdoc": str(base / "arguments.md"),
    "keyboardoc": str(base / "keyboard.md"),
    "pdf": "testpdf",
}

CLICKS = (
    "<Motion>",
    "<ButtonPress-1>",
    "<ButtonRelease-1>",
    "<Double-Button-1>",
    "<Triple-Button-1>",
    "<Button-2>",
    "<ButtonPress-3>",
    "<ButtonRelease-3>",
    "<Control-ButtonRelease-1>",
)

TAGS = [
    "url",
    "link",
    "email",
    "path",
    "promptlink",
    "filelink",
    "commandlink",
    "scriptlink",
    "tablink",
    "bold",
    "italic",
    "highlight",
    "quote",
    "name_user",
    "name_ai",
    "header_1",
    "list",
    "think",
]


def try_themes() -> None:
    from meltdown.app import app
    from meltdown.dialogs import Dialog
    from meltdown.commands import commands

    for name in app.get_themes():
        guarded(f"theme {name}", lambda n=name: commands.run("theme", n))
        wait(250)
        guarded(f"theme {name} dialog", lambda: Dialog.show_confirm("x"))
        wait(60)
        harness.cleanup()

    commands.run("theme", "grey")
    wait(200)


def try_leaving_commands() -> None:
    from meltdown.dialogs import Dialog
    from meltdown.commands import commands

    for name in LEAVING_COMMANDS:
        if name not in commands.commands:
            continue

        harness.ensure_content(TEXTS)
        argument = LEAVING_ARGS.get(name)
        guarded(f"cmd {name}", lambda n=name, a=argument: commands.run(n, a))
        wait(250)

        # Press the last button of whatever dialog came up
        for dialog in list(Dialog.dialog_stack):
            if not dialog.buttons:
                continue

            press = dialog.buttons[-1].command

            if press:
                guarded(f"cmd {name} dialog button", press)

        wait(250)
        harness.cleanup()
        wait(60)


def try_keyboard() -> None:
    from meltdown.app import app
    from meltdown.keyboard import keyboard

    harness.ensure_content(TEXTS)

    # Every registered handler, in each modifier variant
    for key, items in list(keyboard.commands.items()):
        for item in items:
            for variant in ("command", "on_ctrl", "on_shift", "on_ctrl_shift"):
                handler = getattr(item, variant, None)

                if not handler:
                    continue

                harness.ensure_content(TEXTS)
                guarded(f"key {key} {variant}", handler)
                wait(40)
                harness.cleanup()

    harness.ensure_content(TEXTS)
    app.root.focus_force()
    wait(100)

    sequences = (
        "<Control-t>",
        "<Control-w>",
        "<Escape>",
        "<F1>",
        "<F7>",
        "<Control-f>",
        "<Escape>",
        "<Control-Tab>",
        "<Prior>",
        "<Next>",
        "<Home>",
        "<End>",
        "<Control-l>",
        "<Key-a>",
        "<Key-slash>",
        "<BackSpace>",
        "<Return>",
    )

    for sequence in sequences:
        harness.ensure_content(TEXTS)
        guarded(f"event {sequence}", lambda s=sequence: event(app.root, s, when="tail"))
        wait(80)
        harness.cleanup()

    keyboard.reset()


def try_input() -> None:
    from meltdown.menus import Menu
    from meltdown.dialogs import Dialog
    from meltdown.inputcontrol import inputcontrol

    box = inputcontrol.input
    box.set_text("/ab")
    box.focus_set()
    wait(50)

    sequences = (
        "<Tab>",
        "<Tab>",
        "<Up>",
        "<Up>",
        "<Down>",
        "<Control-a>",
        "<Control-z>",
        "<Control-Shift-z>",
        "<Shift-Return>",
        "<Control-BackSpace>",
        "<Double-Button-1>",
        "<Button-2>",
        "<Button-3>",
        "<Button-4>",
        "<Button-5>",
    )

    for sequence in sequences:
        guarded(
            f"input {sequence}",
            lambda s=sequence: event(box, s, when="tail", x=5, y=5),
        )

        wait(60)
        harness.cleanup()

    guarded("submit chain", lambda: inputcontrol.submit(text="/top & /bottom"))
    wait(200)
    text = "/setvar q 5 & /print $q ((date)) ((noun))"
    guarded("submit variables", lambda: inputcontrol.submit(text=text))
    wait(300)
    harness.cleanup()
    guarded("write dialog", inputcontrol.write)
    wait(200)
    dialog = Dialog.current()

    if dialog and dialog.textbox:
        textbox = dialog.textbox

        sequences = (
            "<Key-a>",
            "<Control-a>",
            "<Control-z>",
            "<Tab>",
            "<Button-3>",
            "<Button-4>",
            "<Button-5>",
            "<Control-Return>",
        )

        for sequence in sequences:
            guarded(
                f"textbox {sequence}",
                lambda s=sequence: event(textbox, s, when="tail", x=5, y=5),
            )

            wait(60)
            Menu.hide_all()

    harness.cleanup()


def new_output(name: str) -> Any:
    """Make a filled tab and return its output widget."""
    from meltdown.display import display

    tab_id = display.make_tab(name)
    harness.fill(tab_id, TEXTS)
    wait(800)
    tab = display.get_tab(tab_id)
    return tab.get_output() if tab else None


def try_output_mouse() -> None:
    from meltdown.app import app
    from meltdown.commands import commands

    output = new_output("mouse")
    clicked = []

    for tag in TAGS:
        if (not output) or (not output.winfo_exists()):
            output = new_output("mouse")

        ranges = output.tag_ranges(tag)

        if not ranges:
            continue

        index = f"{ranges[0]}+1c"
        output.see(index)
        app.root.update()
        box = output.bbox(index)

        if not box:
            continue

        x = box[0] + 2
        y = box[1] + (box[3] // 2)
        clicked.append(tag)

        for sequence in CLICKS:
            if not output.winfo_exists():
                break

            warp = sequence == "<Motion>"

            guarded(
                f"mouse {tag} {sequence}",
                lambda s=sequence, w=warp: event(
                    output, s, x=x, y=y, when="tail", warp=w
                ),
            )

            wait(70)
            harness.cleanup()

    harness.check("clickable text found", len(clicked) >= 10, repr(clicked))

    if (not output) or (not output.winfo_exists()):
        output = new_output("wheel")

    wheels = (
        "<Button-4>",
        "<Button-5>",
        "<Shift-Button-4>",
        "<Shift-Button-5>",
        "<Control-Button-4>",
        "<Control-Button-5>",
    )

    for sequence in wheels:
        for _ in range(4):
            guarded(
                f"wheel {sequence}",
                lambda s=sequence: event(output, s, x=50, y=50, when="tail"),
            )

        wait(120)

    commands.run("resetfont")
    wait(150)

    # A drag select with the left button, then the four right button gestures
    drags = (
        (30, 30, 300, 200, 1),
        (300, 100, 30, 100, 3),
        (30, 100, 300, 100, 3),
        (100, 300, 100, 30, 3),
        (100, 30, 100, 300, 3),
    )

    for x1, y1, x2, y2, button in drags:

        def drag(x1: int = x1, y1: int = y1, x2: int = x2, y2: int = y2) -> None:
            b = button
            mid_x = (x1 + x2) // 2
            mid_y = (y1 + y2) // 2
            event(output, f"<ButtonPress-{b}>", x=x1, y=y1, when="tail")
            event(output, f"<B{b}-Motion>", x=mid_x, y=mid_y, when="tail")
            event(output, f"<B{b}-Motion>", x=x2, y=y2, when="tail")
            event(output, f"<ButtonRelease-{b}>", x=x2, y=y2, when="tail")

        guarded(f"drag button {button}", drag)
        wait(150)
        harness.cleanup()


def try_embedded() -> None:
    output = new_output("embedded")

    if not output:
        return

    output.prune_widgets()
    targets = [snippet.text for snippet in output.snippets][:2]

    for table in output.table_widgets.values():
        targets.extend(table.cells[:3])

    for snippet in output.snippets[:1]:
        targets.extend(snippet.header.winfo_children())

    sequences = (
        "<Button-1>",
        "<ButtonRelease-1>",
        "<Double-Button-1>",
        "<Button-2>",
        "<Button-3>",
        "<ButtonRelease-3>",
        "<Button-4>",
        "<Button-5>",
        "<Shift-Button-4>",
        "<Shift-Button-5>",
        "<Enter>",
        "<Leave>",
    )

    for target in targets:
        for sequence in sequences:
            if not target.winfo_exists():
                break

            guarded(
                f"embedded {target.winfo_class()} {sequence}",
                lambda t=target, s=sequence: event(t, s, x=4, y=4, when="tail"),
            )

            wait(40)
            harness.cleanup()


def try_tabs() -> None:
    from meltdown.display import display

    for index in range(5):
        display.make_tab(f"tab{index}")

    wait(300)

    def label(index: int) -> Any:
        pages = display.book.pages
        return pages[min(index, len(pages) - 1)].tab.label

    sequences = (
        "<ButtonPress-1>",
        "<ButtonRelease-1>",
        "<Double-Button-1>",
        "<Button-3>",
        "<ButtonRelease-3>",
        "<Button-4>",
        "<Button-5>",
        "<Shift-ButtonRelease-1>",
        "<Control-ButtonRelease-1>",
        "<Enter>",
        "<Leave>",
    )

    for sequence in sequences:
        guarded(
            f"tab {sequence}",
            lambda s=sequence: event(label(2), s, x=5, y=5, when="tail"),
        )

        wait(80)
        harness.cleanup()

    def drag() -> None:
        tab = label(1)
        event(tab, "<ButtonPress-1>", x=5, y=5, when="tail")
        event(tab, "<B1-Motion>", x=200, y=5, when="tail")
        event(tab, "<B1-Motion>", x=400, y=5, when="tail")
        event(tab, "<ButtonRelease-1>", x=400, y=5, when="tail")

    guarded("tab drag", drag)
    wait(300)

    for sequence in ("<Button-2>", "<ButtonRelease-2>"):
        guarded(
            f"tab {sequence}",
            lambda s=sequence: event(label(1), s, x=5, y=5, when="tail"),
        )

        wait(300)
        harness.cleanup()


def try_menus() -> None:
    from meltdown.app import app
    from meltdown.menus import Menu
    from meltdown.widgets import widgets
    from meltdown.menumanager import menumanager

    keys = (
        "<Down>",
        "<Down>",
        "<Up>",
        "<Next>",
        "<Prior>",
        "<Key-a>",
        "<BackSpace>",
        "<Escape>",
    )

    # Menus are shown and navigated, their items are never invoked
    for name in dir(menumanager):
        menu = getattr(menumanager, name, None)

        if not isinstance(menu, Menu):
            continue

        button = widgets.main_menu_button
        guarded(f"menu {name}", lambda m=menu: m.show(widget=button))
        wait(120)

        for key in keys:
            guarded(
                f"menu {name} {key}",
                lambda k=key: event(app.root, k, when="tail"),
            )

            wait(30)

        harness.cleanup()

    shows = (
        "show_main_menu",
        "show_models_menu",
        "show_tab_menu",
        "show_more_menu",
        "show_tab_list",
        "show_context",
    )

    for name in shows:
        guarded(f"widgets.{name}", getattr(widgets, name))
        wait(150)
        harness.cleanup()


def try_config_fields() -> None:
    from meltdown.config import config
    from meltdown.widgets import widgets

    sequences = (
        "<Button-3>",
        "<Button-4>",
        "<Button-5>",
        "<FocusIn>",
        "<FocusOut>",
        "<Double-Button-1>",
        "<Button-2>",
        "<Return>",
        "<Escape>",
    )

    for key in config.defaults():
        field = widgets.get_widget(key)

        if not field:
            continue

        for sequence in sequences:
            guarded(
                f"field {key} {sequence}",
                lambda f=field, s=sequence: event(f, s, x=3, y=3, when="tail"),
            )

            wait(40)
            harness.cleanup()


def steps() -> None:
    from meltdown.display import display

    harness.sandbox()
    harness.use_generator()
    harness.fill(display.current_tab, TEXTS)
    wait(600)
    try_themes()
    try_leaving_commands()
    try_keyboard()
    try_input()
    try_output_mouse()
    try_embedded()
    try_tabs()
    try_menus()
    try_config_fields()
    launched = {command[0] for _, command in harness.spawned}
    harness.check("program launches intercepted", "xdg-open" in launched)
    harness.check("exit intercepted", "EXIT" in launched)


harness.run(steps)
