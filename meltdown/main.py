#  __  __ ______ _    _______ _____   ______          __ _   _
#  |  \/  |  ____| |  |__   __|  __ \ / __ \ \        / /| \ | |
#  | \  / | |__  | |     | |  | |  | | |  | \ \  /\  / / |  \| |
#  | |\/| |  __| | |     | |  | |  | | |  | |\ \/  \/ /  | . ` |
#  | |  | | |____| |____ | |  | |__| | |__| | \  /\  /   | |\  |
#  |_|  |_|______|______||_|  |_____/ \____/   \/  \/    |_| \_|

# Please don't ruin the code with terrible formatting
# I manually make the code have certain spacing and form

# Standard
import os
import fcntl
import tempfile
from pathlib import Path

# Modules
from .app import app
from .config import config
from .widgets import widgets
from .display import display
from .models import models
from .session import session
from .args import args
from .commands import commands
from .keyboard import keyboard
from .inputcontrol import inputcontrol
from .utils import utils
from .paths import paths
from .console import console
from .listener import listener
from .tasks import tasks
from .memory import memory
from .variables import variables
from .lockets import lockets
from .spellcheck import spellcheck
from .scripts import scripts


def main() -> None:
    now = utils.now()
    title = app.manifest["title"]
    program = app.manifest["program"]
    args.parse()

    if not paths.setup():
        return

    if args.profile:
        pid = f"mlt_{program}_{args.profile}.pid"
    else:
        pid = f"mlt_{program}.pid"

    pid_file = Path(tempfile.gettempdir(), pid)
    fp = pid_file.open("w", encoding="utf-8")

    try:
        fcntl.lockf(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        if not args.force:
            utils.msg(
                f"{title} is already running.\nUse --force to launch multiple instances."
            )

            return

    memory.load()
    config.load()
    app.prepare()
    widgets.make()
    models.setup()
    display.make()
    session.load()
    widgets.setup()
    keyboard.setup()
    commands.setup()
    variables.setup()
    inputcontrol.setup()
    spellcheck.setup()
    lockets.setup()
    app.setup(now)
    console.start()
    listener.start()
    tasks.start_all()

    # Create singleton
    fp.write(str(os.getpid()))
    fp.flush()

    if args.time and (not args.quiet):
        msg, now = utils.check_time("Ready", now)
        utils.msg(msg)

    try:
        app.run()
    except KeyboardInterrupt:
        pass
    except BaseException as e:
        utils.error(e)
    finally:
        # Saves are delayed half a second. One still waiting when the window
        # goes away would be lost: a closed tab or a cleared conversation
        # came back on the next start, a changed setting was forgotten.
        for pending in (session, config):
            try:
                pending.flush()
            except BaseException as e:
                utils.error(e)

        # Scripts run in their own process group and would outlive the app
        scripts.stop_all()


if __name__ == "__main__":
    main()
