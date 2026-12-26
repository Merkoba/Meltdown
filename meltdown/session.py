from __future__ import annotations

# Standard
import json
from typing import Any
from pathlib import Path
from collections import OrderedDict

# Modules
from .app import app
from .args import args
from .utils import utils
from .shared import shared
from .display import display
from .paths import paths
from .dialogs import Dialog, Commands
from .files import files as filesctrl
from .close import close
from .tests import tests
from .memory import memory


# A session file can be edited by hand or come back damaged from a sync tool
# and still be valid JSON. The helpers below keep every loaded field the type
# the rest of the app expects, so one wrong value can't lose a conversation
# or, as a number used as an id did, make every later save fail.


def clean_str(value: Any, default: str = "") -> str:
    """Text stays, nothing becomes the default, anything else is made text."""
    if isinstance(value, str):
        return value

    if value is None:
        return default

    return str(value)


def clean_opt_str(value: Any) -> str | None:
    """Like clean_str for the fields that can be unset."""
    if value is None:
        return None

    return clean_str(value)


def clean_float(value: Any) -> float | None:
    """A number, or None for anything that isn't one."""
    if isinstance(value, bool) or (not isinstance(value, (int, float))):
        return None

    return value


def clean_int(value: Any) -> int | None:
    """A whole number, or None for anything that isn't one."""
    if isinstance(value, bool) or (not isinstance(value, int)):
        return None

    return value


def clean_bool(value: Any, default: bool) -> bool:
    """A boolean, or the default for anything that isn't one."""
    if isinstance(value, bool):
        return value

    return default


class Item:
    @staticmethod
    def from_dict(data: dict[str, Any]) -> Item:
        files = data.get("files")

        if not isinstance(files, list):
            files = []

        return Item(
            id_=clean_str(data.get("id"), "no_id"),
            model=clean_str(data.get("model")),
            user=clean_str(data.get("user")),
            ai=clean_str(data.get("ai")),
            files=[file for file in files if isinstance(file, str)],
            date=clean_float(data.get("date")),
            duration=clean_float(data.get("duration")),
            seed=clean_int(data.get("seed")),
            history=clean_int(data.get("history")),
            max_tokens=clean_int(data.get("max_tokens")),
            temperature=clean_float(data.get("temperature")),
            format_=clean_opt_str(data.get("format")),
            name_ai=clean_opt_str(data.get("name_ai")),
            avatar_ai=clean_opt_str(data.get("avatar_ai")),
            prepend=clean_opt_str(data.get("prepend")),
            append=clean_opt_str(data.get("append")),
            tokens_per_second=clean_float(data.get("tokens_per_second")),
            input_tokens=clean_int(data.get("input_tokens")),
            output_tokens=clean_int(data.get("output_tokens")),
            show_prompt=clean_bool(data.get("show_prompt"), True),
            skip_history=clean_bool(data.get("skip_history"), False),
            is_image=clean_bool(data.get("is_image"), False),
        )

    def __init__(
        self,
        id_: str,
        model: str,
        user: str,
        ai: str,
        files: list[str],
        date: float | None,
        duration: float | None,
        seed: int | None,
        history: int | None,
        max_tokens: int | None,
        temperature: float | None,
        format_: str | None,
        name_ai: str | None,
        avatar_ai: str | None,
        prepend: str | None,
        append: str | None,
        tokens_per_second: float | None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        show_prompt: bool = True,
        skip_history: bool = False,
        is_image: bool = False,
    ) -> None:
        if id_ and (id_ != "no_id"):
            self.id = id_
        else:
            self.id = self.get_id()

        self.date = date
        self.duration = duration
        self.user = user
        self.ai = ai
        self.files = files
        self.model = model
        self.seed = seed
        self.history = history
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.format = format_
        self.name_ai = name_ai
        self.avatar_ai = avatar_ai
        self.prepend = prepend
        self.append = append
        self.tokens_per_second = tokens_per_second
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.show_prompt = show_prompt
        self.skip_history = skip_history
        self.is_image = is_image

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "date": self.date,
            "duration": self.duration,
            "user": self.user,
            "ai": self.ai,
            "files": self.files,
            "model": self.model,
            "seed": self.seed,
            "history": self.history,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "format": self.format,
            "prepend": self.prepend,
            "name_ai": self.name_ai,
            "avatar_ai": self.avatar_ai,
            "append": self.append,
            "tokens_per_second": self.tokens_per_second,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "show_prompt": self.show_prompt,
            "skip_history": self.skip_history,
            "is_image": self.is_image,
        }

    def get_id(self) -> str:
        now = utils.now()
        word = utils.random_word()
        return f"{now}_{word}"


class Conversation:
    def __init__(
        self,
        id_: str,
        name: str,
        created: float = 0.0,
        last_modified: float = 0.0,
        pin: bool = False,
        named: bool = False,
    ) -> None:
        self.id = id_
        self.name = name
        self.items: list[Item] = []
        self.last_modified = last_modified
        self.pin = pin
        self.named = named

        if created <= 0.0:
            self.created = utils.now()
        else:
            self.created = created

    def add(self, data: dict[str, Any]) -> Item:
        item = Item.from_dict(data)
        self.last_modified = utils.now()
        self.items.append(item)
        self.limit()
        session.do_save()
        return item

    def update(self) -> None:
        self.last_modified = utils.now()
        session.do_save()

    def limit(self) -> None:
        # The limit users know about is max_items, which stops new prompts
        # with a message. This used to cut at a hidden 50 instead, silently
        # deleting the oldest items of any longer conversation.
        max_items = max(shared.max_log, args.max_items)

        self.items = self.items[-max_items:]

    def clear(self) -> None:
        self.last_modified = utils.now()
        self.items = []
        session.save()

    def is_empty(self) -> bool:
        return len(self.items) == 0

    def set_name(self, name: str) -> None:
        self.name = name
        session.save()

    def set_pin(self, value: bool) -> None:
        self.pin = value
        session.save()

    def print(self, replay: bool = False) -> None:
        if not self.items:
            return

        tab = display.get_tab_by_conversation_id(self.id)

        if not tab:
            return

        if not args.auto_bottom:
            display.disable_auto_bottom(tab.tab_id)

        for item in self.items:
            has_user = bool(item.user) or bool(item.files)

            if has_user:
                if item.show_prompt:
                    display.prompt(
                        "user",
                        item.user,
                        tab_id=tab.tab_id,
                        to_bottom=False,
                        files=item.files,
                        model=item.model,
                    )

                    if replay:
                        display.format_text(tab.tab_id)

            if item.ai or (not has_user):
                display.prompt(
                    "ai",
                    item.ai,
                    tab_id=tab.tab_id,
                    to_bottom=False,
                    model=item.model,
                    name_ai=item.name_ai,
                    avatar_ai=item.avatar_ai,
                )

                if replay:
                    display.format_text(tab.tab_id)

        if not replay:
            display.format_text(tab.tab_id)

        display.enable_auto_bottom(tab.tab_id)
        display.check_scroll_buttons(tab.tab_id)

    def to_dict(self) -> dict[str, Any]:
        item_list = [item.to_dict() for item in self.items]

        return {
            "id": self.id,
            "name": self.name,
            "created": self.created,
            "last_modified": self.last_modified,
            "pin": self.pin,
            "named": self.named,
            "items": item_list,
        }

    def count(self) -> int:
        return len(self.items)


class Session:
    def __init__(self) -> None:
        self.conversations: OrderedDict[str, Conversation] = OrderedDict()
        self.save_after = ""

        # Conversations of the loaded file that got no tab (--max-tabs), as
        # they were read. They are written back on every save.
        self.unopened: list[dict[str, Any]] = []

    def get_id(self) -> str:
        now = utils.now()
        word = utils.random_word()
        num = len(self.conversations)
        return f"{now}_{word}_{num}"

    def add(
        self, name: str, conv_id: str | None = None, position: str = "end"
    ) -> Conversation:
        if not conv_id:
            conv_id = self.get_id()

        conversation = Conversation(conv_id, name)
        conversation.last_modified = utils.now()

        if position == "start":
            self.conversations = OrderedDict(
                [(conv_id, conversation), *self.conversations.items()]
            )
        else:
            self.conversations[conv_id] = conversation

        return conversation

    def remove(self, conversation_id: str) -> None:
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            self.save()

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        return self.conversations.get(conversation_id)

    def clear(self, conversation_id: str) -> None:
        if conversation_id in self.conversations:
            self.conversations[conversation_id].clear()
            self.save()

    def clear_save(self) -> None:
        if self.save_after:
            app.root.after_cancel(self.save_after)
            self.save_after = ""

    def save(self) -> None:
        if not app.exists():
            return

        self.clear_save()
        self.save_after = app.root.after(shared.save_delay, lambda: self.do_save())

    def flush(self) -> None:
        """Write a save that is still waiting, for when the app is closing."""
        if not self.save_after:
            return

        # The timer died with the window, there is nothing left to cancel
        self.save_after = ""

        self.do_save()

    def do_save(self) -> None:
        self.clear_save()

        if args.temporary:
            return

        if not paths.session.exists():
            paths.session.parent.mkdir(parents=True, exist_ok=True)

        try:
            filesctrl.write_atomic(paths.session, self.to_json())
        except BaseException as e:
            utils.error(f"Failed to save session: {e}")

    def load_arg(self) -> None:
        try:
            name = args.session

            if not name.endswith(".json"):
                name += ".json"

            path = Path(name)

            if (not path.exists()) or (not path.is_file()):
                path = Path(paths.sessions, name)

            if (not path.exists()) or (not path.is_file()):
                args.session = ""
                self.load()
                return

            self.load_items(path)
        except BaseException as e:
            utils.error(e)
            args.session = ""
            self.load()

    def load(self) -> None:
        if args.session:
            self.load_arg()
            return

        if args.clean:
            return

        path = paths.session

        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(exist_ok=True)
        try:
            self.load_items(path)
        except BaseException as e:
            utils.error(e)

    def reset(self) -> None:
        self.conversations = OrderedDict()
        close.close_all(force=True)

    def load_items(self, path: Path) -> None:
        # Read and validate before closing anything, so a broken
        # file can't wipe the tabs that are currently open.
        try:
            items = filesctrl.load(path)
        except BaseException:
            self.keep_broken(path)

            if not args.quiet:
                utils.msg("Creating empty session.json")

            items = []

        if not isinstance(items, list):
            self.keep_broken(path)
            utils.error(f"Invalid session format in {path}")
            items = []

        if args.test:
            test = tests.get(args.test)

            if test:
                items.append(test)

        if not items:
            return

        close.close_all(force=True, make_empty=False)
        self.unopened = []
        damaged = False
        seen: set[str] = set()

        def leave_unopened(start: int) -> None:
            self.unopened = [it for it in items[start:] if isinstance(it, dict)]

        for i, item in enumerate(items):
            # The ones that don't fit used to be dropped here, and the next
            # save wrote the file without them: starting once with a lower
            # --max-tabs deleted every conversation past it.
            if (args.max_tabs > 0) and (i >= args.max_tabs):
                leave_unopened(i)
                break

            if not isinstance(item, dict):
                damaged = True
                continue

            try:
                conv_id = item.get("id")

                # Saving needs a text id, and two tabs can't share one
                if (not conv_id) or (not isinstance(conv_id, str)) or (conv_id in seen):
                    conv_id = self.get_id()

                seen.add(conv_id)
                its = item.get("items")

                if not isinstance(its, list):
                    its = []

                convo = Conversation(
                    conv_id,
                    name=clean_str(item.get("name"), "Unknown"),
                    created=clean_float(item.get("created")) or 0.0,
                    last_modified=clean_float(item.get("last_modified")) or 0.0,
                    pin=clean_bool(item.get("pin"), False),
                    named=clean_bool(item.get("named"), False),
                )

                for it in its:
                    if not isinstance(it, dict):
                        damaged = True
                        continue

                    try:
                        item_obj = Item.from_dict(it)
                        convo.items.append(item_obj)
                    except BaseException as e:
                        damaged = True

                        utils.error(
                            f"Failed to load item in conversation {convo.id}: {e}"
                        )

                self.conversations[convo.id] = convo

                tab_id = display.make_tab(
                    convo.name,
                    convo.id,
                    select_tab=False,
                    save=False,
                    named=convo.named,
                )

                if not tab_id:
                    del self.conversations[convo.id]
                    leave_unopened(i)
                    break
            except BaseException as e:
                damaged = True
                utils.error(f"Failed to load conversation: {e}")

        # Whatever could not be loaded is gone from the file at the next save
        if damaged:
            self.keep_broken(path, partial=True)

        if self.unopened and (not args.quiet):
            num = len(self.unopened)

            utils.msg(
                f"{num} conversations were not opened (--max-tabs is {args.max_tabs}),"
                " they are kept in the session file"
            )

    def keep_broken(self, path: Path, partial: bool = False) -> None:
        """Back up an unreadable main session file before it gets overwritten."""

        if path != paths.session:
            return

        backup = filesctrl.backup_broken(path)

        if backup:
            what = "Part of the session" if partial else "Session"
            utils.msg(f"{what} could not be read, a copy was kept at {backup}")

    def save_state(self, name: str | None = None) -> None:
        if name == "last":
            self.save_last()
            return

        if not paths.sessions.exists():
            paths.sessions.mkdir(parents=True, exist_ok=True)

        if name:
            file_path = str(Path(paths.sessions, f"{name}.json"))
        else:
            initial_dir = paths.sessions
            file_path = app.save_file(app.lang("save_session"), initial_dir)

        if not file_path:
            return

        path = Path(file_path)

        try:
            filesctrl.write_atomic(path, self.to_json())
            memory.set_value("last_session", path.stem)

            if not args.quiet:
                utils.saved_path(path)
        except BaseException as e:
            utils.error(f"Failed to save state: {e}")

    def load_state(self, name: str | None = None) -> None:
        if name == "last":
            self.load_last()
            return

        if not paths.sessions.exists():
            paths.sessions.mkdir(parents=True, exist_ok=True)

        if name:
            fname = filesctrl.full_name(name)
            path = Path(paths.sessions, fname)
        else:
            initial_dir = paths.sessions
            file_path = app.pick_file(app.lang("load_session"), initial_dir)

            if not file_path:
                return

            path = Path(file_path)

        if (not path.exists()) or (not path.is_file()):
            if not args.quiet:
                display.print(app.lang("session_not_found"))

            return

        try:
            self.load_items(path)
            memory.set_value("last_session", path.stem)
            display.select_last_tab()
            self.save()
        except BaseException as e:
            utils.error(e)

    def update(self) -> None:
        tabs = display.tab_ids()
        new_items = OrderedDict()

        for tab_id in tabs:
            tab = display.get_tab(tab_id)

            if not tab:
                continue

            conversation = self.get_conversation(tab.conversation_id)

            if not conversation:
                continue

            new_items[conversation.id] = conversation

        self.conversations = new_items
        self.save()

    def to_json(self) -> str:
        def check(conversation: Conversation) -> bool:
            if conversation.id.startswith("ignore"):
                return False

            if not args.allow_empty:
                if not conversation.items:
                    return False

            return True

        sessions_list = [
            conversation.to_dict()
            for conversation in self.conversations.values()
            if check(conversation)
        ]

        return json.dumps(sessions_list + self.unopened, indent=4)

    def menu(self) -> None:
        cmds = Commands()
        cmds.add(app.lang("cmd_open"), lambda a: self.open_directory())
        cmds.add(app.lang("cmd_load"), lambda a: self.load_state())
        cmds.add(app.lang("cmd_save"), lambda a: self.save_state())
        Dialog.show_dialog(app.lang("title_sessions_menu"), commands=cmds)

    def save_last(self) -> None:
        if not memory.last_session:
            return

        self.save_state(memory.last_session)

    def load_last(self) -> None:
        if not memory.last_session:
            return

        self.load_state(memory.last_session)

    def count(self) -> int:
        return sum(c.count() for c in self.conversations.values())

    def open_directory(self) -> None:
        paths.sessions.mkdir(parents=True, exist_ok=True)
        app.open_generic(str(paths.sessions))

    def get_last_conversation(self) -> Conversation | None:
        if not self.conversations:
            return None

        valid = [c for c in self.conversations.values() if not c.is_empty()]

        if not valid:
            return None

        return max(valid, key=lambda c: c.last_modified)


session = Session()
