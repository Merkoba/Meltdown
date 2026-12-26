"""Streams, scripts, links, sessions and rendering limits, one behavior at a time."""

from __future__ import annotations

# Standard
import sys
import json
import time
import queue
import shutil
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))

from harness import Harness, prepare

base = prepare(["--quiet"])
scripts_dir = base / "media" / "scripts"
scripts_dir.mkdir(parents=True, exist_ok=True)

for fixture in (Path(__file__).parent / "fixtures").glob("*.py"):
    shutil.copy(fixture, scripts_dir / fixture.name)

harness = Harness()
check = harness.check
wait = harness.wait


def start_generator(tab_id: str, text: str) -> None:
    """Start a stream fed by hand through the generator queue."""
    from meltdown.models import models

    models.generator_queues[tab_id] = queue.Queue()
    prompt = {"text": text, "model": "Generator", "generator": True}
    models.stream(prompt, tab_id=tab_id)


def check_streams() -> None:
    from meltdown.close import close
    from meltdown.models import models
    from meltdown.display import display
    from meltdown.widgets import widgets

    tab_1 = display.current_tab
    start_generator(tab_1, "hi")
    wait(300)
    models.generator_queues[tab_1].put("Hello ")
    models.generator_queues[tab_1].put("world")
    models.generator_queues[tab_1].put(None)
    wait(1200)
    tabconvo = display.get_tab_convo(tab_1)
    answer = tabconvo.convo.items[-1].ai if tabconvo and tabconvo.convo.items else None
    check("generator stream saved", answer == "Hello world", repr(answer))
    check("stream state cleared", not models.streaming)

    # The stream thread blocks on its queue, stopping has to release it
    start_generator(tab_1, "again")
    wait(300)
    thread = models.stream_threads.get(tab_1)
    models.generator_queues[tab_1].put("part")
    wait(300)
    widgets.stop_stream()
    wait(800)
    check("stop releases generator thread", thread and (not thread.is_alive()))

    # What was on screen when the stream was stopped used to be thrown away
    tabconvo = display.get_tab_convo(tab_1)
    kept = tabconvo.convo.items[-1].ai if tabconvo and tabconvo.convo.items else None
    check("stopped stream keeps its text", kept == "part", repr(kept))

    tab_2 = display.make_tab("second")
    start_generator(tab_2, "x")
    wait(300)
    thread_2 = models.stream_threads.get(tab_2)
    tab = display.get_tab(tab_2)
    output = tab.get_output() if tab else None
    close.close(tab_2, force=True)
    wait(800)
    stopped = thread_2 and (not thread_2.is_alive())
    check("tab close stops stream", stopped and (tab_2 not in models.streaming_tabs))
    check("closed tab hidden at once", output and (not output.winfo_ismapped()))
    wait(2600)
    check("closed tab widgets destroyed", output and (not output.winfo_exists()))
    first = display.get_tab(tab_1)
    check("other tab survives", first and first.get_output().winfo_exists())


def tagged_text(output: Any, tag: str, text: str) -> bool:
    """Check if a piece of text in the output carries the given tag."""
    ranges = output.tag_ranges(tag)

    for index in range(0, len(ranges), 2):
        if text in output.get(ranges[index], ranges[index + 1]):
            return True

    return False


def check_links_and_tools() -> None:
    from meltdown.run import run
    from meltdown.args import args
    from meltdown.config import config
    from meltdown.dialogs import Dialog
    from meltdown.display import display
    from meltdown.tooltools import tooltools

    output = display.get_current_output()
    ran: list[int] = []

    if output:
        output.run_link_command("Click me", "/about", lambda: ran.append(1))
        wait(200)
        check("disguised link asks first", (not ran) and Dialog.current())
        Dialog.hide_all()
        wait(200)
        output.run_link_command("/about", "/about", lambda: ran.append(1))
        check("plain link runs", ran == [1])
        Dialog.hide_all()
        wait(200)

        # A chained command pushed out of view by spaces must be shown in full
        ran.clear()
        padded = "/about" + (" " * 400) + "& /program sh"
        output.run_link_command(padded, padded, lambda: ran.append(1))
        wait(200)
        check("padded plain link asks first", (not ran) and Dialog.current())
        Dialog.hide_all()
        wait(200)
        output.run_link_command("Click me", padded, lambda: ran.append(1))
        wait(200)
        dialog = Dialog.current()
        shown = str(dialog.text_label.cget("text")) if dialog else ""
        check("padded command fully shown", "/about & /program sh" in shown)
        Dialog.hide_all()
        wait(200)
        long_cmd = "/say " + ("word " * 100) + "& /program sh"
        output.run_link_command("Click me", long_cmd, lambda: ran.append(1))
        wait(200)
        dialog = Dialog.current()
        box = dialog.msgbox.get("1.0", "end") if dialog and dialog.msgbox else ""
        check("long command fully shown", (not ran) and ("& /program sh" in box))
        Dialog.hide_all()
        wait(200)

    # The "none" setting has to stop the model from writing these links
    for mode, expected in (("none", False), ("ai", True)):
        args.markdown_promptlink = mode
        args.markdown_scriptlink = mode
        link_tab = display.make_tab(f"links {mode}")
        harness.fill(link_tab, ["%@do it%@Clicklabel%@ and @$hello@$Runlabel@$ here"])
        wait(400)
        link_output = display.get_output(link_tab)
        found_prompt = False
        found_script = False

        # The intro can have links of its own, so look for these labels
        if link_output:
            found_prompt = tagged_text(link_output, "promptlink", "Clicklabel")
            found_script = tagged_text(link_output, "scriptlink", "Runlabel")

        check(f"promptlink parsed with {mode}", found_prompt == expected)
        check(f"scriptlink parsed with {mode}", found_script == expected)

    config.search_tool = "no"
    tooltools.toggle("search")
    first = config.search_tool
    tooltools.toggle("search")
    second = config.search_tool
    check("tool toggle both ways", (first, second) == ("yes", "no"))
    run.run_shell("echo hello_shell")
    wait(1500)
    dialog = Dialog.current()
    text = dialog.msgbox.get("1.0", "end") if dialog and dialog.msgbox else ""
    check("shell output dialog", "hello_shell" in text)
    Dialog.hide_all()
    wait(200)


def check_scripts() -> None:
    from meltdown.models import models
    from meltdown.dialogs import Dialog
    from meltdown.display import display
    from meltdown.scripts import scripts
    from meltdown.widgets import widgets

    tab_3 = display.make_tab("script")
    scripts.run("asktest")
    wait(2500)
    dialog = Dialog.current()
    check("script input dialog shown", dialog and dialog.entry)

    # Dismissing instead of answering must not leave the script waiting
    Dialog.hide_all()

    wait(2500)
    tabconvo = display.get_tab_convo(tab_3)
    texts = [item.ai for item in tabconvo.convo.items] if tabconvo else []
    released = any(text.startswith("got:''") for text in texts)
    check("script released after dismiss", released, repr(texts))
    check("script exited", tab_3 not in scripts.running_scripts)
    tab_4 = display.make_tab("gen")
    scripts.run("gentest")
    wait(2500)
    thread = models.stream_threads.get(tab_4)
    check("generator script streaming", thread and thread.is_alive())
    widgets.stop_stream()
    wait(1500)
    ended = thread and (not thread.is_alive())
    check("stopping script ends its generator", ended)
    check("stopped script is gone", tab_4 not in scripts.running_scripts)


def check_sessions() -> None:
    from meltdown.close import close
    from meltdown.paths import paths
    from meltdown.display import display
    from meltdown.session import Conversation, session

    paths.sessions.mkdir(parents=True, exist_ok=True)
    (paths.sessions / "broken.json").write_text("{nope", encoding="utf-8")
    before = display.num_tabs()
    session.load_state("broken")
    wait(300)
    check("corrupt session keeps tabs", display.num_tabs() == before)
    session.save_state("good")
    wait(300)
    session.load_state("good")
    wait(800)
    has_items = any(convo.items for convo in session.conversations.values())
    check("session roundtrip", (display.num_tabs() >= 1) and has_items)
    session.do_save()
    saved = json.loads(paths.session.read_text(encoding="utf-8"))
    check("session.json valid", isinstance(saved, list))

    # Saves are delayed, one still waiting at exit has to be written then
    marker = display.make_tab("flushme", save=False)
    session.save()
    session.flush()
    saved = json.loads(paths.session.read_text(encoding="utf-8"))
    check("pending save flushed", any(c["name"] == "flushme" for c in saved))
    close.close(marker, force=True)

    # Long conversations used to be cut to 50 items without notice
    convo = Conversation("ignore_limit", "Limit")
    original_save = session.do_save
    session.do_save = lambda: None  # type: ignore[method-assign]

    for index in range(120):
        convo.add({"user": str(index), "ai": "a"})

    session.do_save = original_save  # type: ignore[method-assign]
    check("long conversation kept whole", len(convo.items) == 120)

    for index in range(6):
        tab_id = display.make_tab(f"t{index}")
        close.close(tab_id, force=True)

    wait(3000)
    check("rapid open and close", display.num_tabs() >= 1)


def check_rendering_limits() -> None:
    from meltdown.close import close
    from meltdown.display import display

    # One token repeated on a single line, as written by a model stuck in a
    # loop. This used to keep the window frozen for hours.
    tab_id = display.make_tab("loop")
    started = time.time()
    harness.fill(tab_id, [("**a" * 3400)[:9990]])
    wait(200)
    check("repeated token line renders", (time.time() - started) < 60)
    close.close(tab_id, force=True)

    # A table taller than an X window can be. This used to kill the app.
    tab_id = display.make_tab("table")
    rows = "| 1 | 2 | 3 |\n" * 2000
    harness.fill(tab_id, [f"| a | b | c |\n|---|---|---|\n{rows}"])
    wait(2000)
    output = display.get_output(tab_id)
    tables = list(output.table_widgets.values()) if output else []
    table = tables[0] if tables else None
    height = table.grid_frame.winfo_reqheight() if table else 0
    check("huge table is cut to fit", table and (0 < height < 32000), str(height))
    check("huge table says it is cut", table and table.cut_notice)
    check("huge table copies whole", table and (len(table.get_table_data()) == 2001))
    close.close(tab_id, force=True)
    wait(300)


def check_session_shapes() -> None:
    from meltdown.args import args
    from meltdown.paths import paths
    from meltdown.display import display
    from meltdown.session import session

    # Valid JSON with the wrong types in it: nothing may be lost, and the
    # number used as an id may not break saving.
    odd = [
        {"id": 5, "name": None, "created": "x", "items": [{"user": 1, "ai": None}]},
        {"id": "same", "name": "A", "items": [{"user": "u", "ai": "a", "files": 3}]},
        {"id": "same", "name": "B", "pin": "yes", "items": None},
        {"id": "last", "name": "C", "items": [{"user": "keep", "ai": "me"}]},
    ]

    path = paths.sessions / "odd.json"
    path.write_text(json.dumps(odd), encoding="utf-8")
    session.load_state("odd")
    wait(800)
    check("odd session loads every tab", display.num_tabs() == 4)
    saved = json.loads(session.to_json())
    ids = [convo["id"] for convo in saved]
    unique_text = all(isinstance(id_, str) for id_ in ids) and (len(set(ids)) == 4)
    check("odd session ids repaired", unique_text, repr(ids))

    # Conversations over --max-tabs get no tab, but they stay in the file
    original = args.max_tabs
    args.max_tabs = 2
    session.load_state("odd")
    wait(800)
    saved = json.loads(session.to_json())
    check("max tabs limits the tabs", display.num_tabs() == 2)
    check("max tabs keeps the rest saved", saved[-1]["id"] == "last", repr(len(saved)))
    args.max_tabs = original
    session.do_save()
    session.load_items(paths.session)
    wait(800)
    check("unopened tabs come back", display.num_tabs() == 4)


def steps() -> None:
    from meltdown.display import display

    check("startup", display.num_tabs() >= 1)
    harness.use_generator()
    check_streams()
    check_links_and_tools()
    check_scripts()
    check_sessions()
    check_rendering_limits()
    check_session_shapes()


harness.run(steps)
