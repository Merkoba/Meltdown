# Standard
import queue
import select
import struct
import sys
import threading
import urllib.parse
import tkinter as tk
from Xlib.display import Display
from Xlib import X, Xatom
from Xlib.protocol.event import ClientMessage
from Xlib.error import XError

# Modules
from .app import app


class DropReceiver(threading.Thread):
    def __init__(self, target_win_id, callback_queue):
        super().__init__(daemon=True)
        self.win_id = target_win_id
        self.q = callback_queue
        self.running = True

    def uris_to_paths(self, raw):
        paths = []

        try:
            text = raw.decode("utf-8", errors="replace")
        except Exception:
            text = raw.decode("latin-1", errors="replace")

        for line in text.splitlines():
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parsed = urllib.parse.urlparse(line)

            if parsed.scheme == "file":
                paths.append(urllib.parse.unquote(parsed.path))
            else:
                paths.append(line)

        return paths

    def send_client_message(self, d, dest_id, msg_type, data32_list):
        try:
            ev = ClientMessage(
                window=dest_id,
                client_type=msg_type,
                data=(32, list(data32_list)),
            )

            dest = d.create_resource_object("window", dest_id)
            dest.send_event(ev, propagate=False, event_mask=X.NoEventMask)
            d.flush()
        except XError:
            pass

    def parse_data32(self, ev):
        raw = ev.data

        if isinstance(raw, (list, tuple)):
            if len(raw) == 5 and isinstance(raw[0], int):
                return raw

            if len(raw) == 2 and raw[0] == 32 and isinstance(raw[1], (list, tuple)):
                return raw[1]

        if isinstance(raw, bytes):
            try:
                return struct.unpack("<IIIII", raw[:20])
            except struct.error:
                pass

        raise RuntimeError(f"Unknown ClientMessage data layout: {raw!r}")

    def run(self):
        try:
            d = Display()
        except Exception as e:
            print("Failed to open X display:", e, file=sys.stderr)
            return

        names = [
            "XdndAware", "XdndEnter", "XdndPosition", "XdndStatus",
            "XdndLeave", "XdndDrop", "XdndFinished", "XdndSelection",
            "XdndActionCopy", "XdndActionLink", "XdndActionMove",
            "XdndActionAsk", "XdndActionPrivate", "XdndTypeList",
            "text/uri-list",
        ]

        atoms = {n: d.intern_atom(n) for n in names}
        win = d.create_resource_object("window", self.win_id)
        win.change_property(atoms["XdndAware"], Xatom.ATOM, 32, [5])
        d.flush()
        fd = d.fileno()
        source_win = None
        accepted = False

        while self.running:
            try:
                readable, _, _ = select.select([fd], [], [], 0.05)

                if fd not in readable:
                    continue

                ev = d.next_event()

                if ev.type == X.ClientMessage:
                    vals = self.parse_data32(ev)
                    msg_type = ev.client_type

                    if msg_type == atoms["XdndEnter"]:
                        source_win = vals[0]
                        flags = vals[1]
                        has_more = bool(flags & 1)

                        if has_more:
                            try:
                                src = d.create_resource_object("window", source_win)

                                prop = src.get_full_property(
                                    atoms["XdndTypeList"], Xatom.ATOM, sizehint=256
                                )

                                if prop and prop.value:
                                    accepted = atoms["text/uri-list"] in prop.value
                                else:
                                    accepted = False
                            except XError:
                                accepted = False
                        else:
                            accepted = atoms["text/uri-list"] in (vals[2], vals[3], vals[4])

                    elif msg_type == atoms["XdndPosition"]:
                        source_win = vals[0]

                        if accepted:
                            flags = 1
                            reply_action = atoms["XdndActionCopy"]
                        else:
                            flags = 0
                            reply_action = 0

                        self.send_client_message(
                            d, source_win, atoms["XdndStatus"],
                            [self.win_id, flags, 0, 0, reply_action],
                        )

                    elif msg_type == atoms["XdndLeave"]:
                        source_win = None
                        accepted = False

                    elif msg_type == atoms["XdndDrop"]:
                        source_win = vals[0]
                        ts = vals[2]

                        win.convert_selection(
                            atoms["XdndSelection"],
                            atoms["text/uri-list"],
                            atoms["XdndSelection"],
                            ts,
                        )

                        d.flush()

                elif ev.type == X.SelectionNotify:
                    success = False

                    try:
                        prop_atom = ev.property

                        if prop_atom not in (X.NONE, 0):
                            prop = win.get_full_property(
                                prop_atom, X.AnyPropertyType, sizehint=2**20
                            )

                            if prop and prop.value:
                                raw = prop.value

                                if isinstance(raw, list):
                                    raw = b"".join(
                                        bytes([b]) if isinstance(b, int) else b
                                        for b in raw
                                    )

                                paths = self.uris_to_paths(raw)

                                if paths:
                                    self.q.put(paths)
                                    success = True
                            try:
                                win.delete_property(atoms["XdndSelection"])
                            except XError:
                                pass
                    except Exception as exc:
                        print("Error handling selection:", exc, file=sys.stderr)
                    finally:
                        if source_win:
                            self.send_client_message(
                                d, source_win, atoms["XdndFinished"],
                                [self.win_id, 1 if success else 0, 0, 0, atoms["XdndActionCopy"]],
                            )

                            source_win = None

            except Exception as exc:
                print("XDND loop error:", exc, file=sys.stderr)

    def stop(self):
        self.running = False


class DropManager:
    def __init__(self, widget=None, on_paths=None):
        if widget is None:
            widget = tk._default_root

        self.root = widget
        self.callback = on_paths
        self.queue = queue.Queue()
        self.receiver = None

    def poll(self):
        if self.root is None:
            return

        try:
            while True:
                paths = self.queue.get_nowait()

                if self.callback is not None:
                    self.callback(paths)

        except queue.Empty:
            pass

        if self.root is not None:
            try:
                self.root.after(50, self.poll)
            except tk.TclError:
                pass

    def begin(self):
        if self.root is None:
            return

        self.root.wait_visibility()
        if self.root.tk.call("tk", "windowingsystem") != "x11":
            return

        win_id = self.root.winfo_id()
        self.receiver = DropReceiver(win_id, self.queue)
        self.receiver.start()
        self.poll()

    def start(self):
        if self.root is None:
            return

        self.root.after(100, self.begin)

    def stop(self):
        if self.receiver is not None:
            self.receiver.stop()
            self.receiver = None

        self.root = None


class Drop:
    def on_files_dropped(paths):
        for path in paths:
            print(f"Dropped file: {path}")

    def start(self) -> None :
        self.manager = DropManager(widget=app.root, on_paths=self.on_files_dropped)
        self.manager.start()

    def stop(self) -> None :
        self.manager.stop()


drop = Drop()