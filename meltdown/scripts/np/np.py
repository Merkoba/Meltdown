import dbus  # type: ignore
from typing import Any


def main(api: Any) -> None:
    bus = dbus.SessionBus()

    for name in bus.list_names():
        if name.startswith("org.mpris.MediaPlayer2"):
            try:
                player = bus.get_object(name, "/org/mpris/MediaPlayer2")
                props = dbus.Interface(player, "org.freedesktop.DBus.Properties")
                status = props.Get("org.mpris.MediaPlayer2.Player", "PlaybackStatus")

                if status == "Playing":
                    metadata = props.Get("org.mpris.MediaPlayer2.Player", "Metadata")
                    artist = str(metadata.get("xesam:artist", ["Unknown"])[0])
                    title = str(metadata.get("xesam:title", "Unknown"))
                    album = str(metadata.get("xesam:album", "Unknown"))
                    items = []

                    if artist:
                        items.append(f"Artist: {artist}")

                    if title:
                        items.append(f"Title: {title}")

                    if album:
                        items.append(f"Album: {album}")

                    api.prompt(
                        "Say something about what I'm listening to.\n"
                        + "\n".join(items)
                    )

                    return
            except dbus.DBusException:
                pass
