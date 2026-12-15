from __future__ import annotations

# Standard
import shutil
import threading
import subprocess

# Modules
from .app import app
from .utils import utils
from .dialogs import Dialog


class Run:
    def run_async(self, cmds: list[str], title: str) -> None:
        """Run a program without blocking the interface and show its output when done."""

        def work() -> None:
            try:
                # No stdin: a program waiting for input would never finish
                result = subprocess.run(
                    cmds,
                    capture_output=True,
                    text=True,
                    check=False,
                    stdin=subprocess.DEVNULL,
                )

                message = result.stdout if result.returncode == 0 else result.stderr
                message = message.strip()
            except Exception as e:
                utils.error(e)
                message = f"Error: {e}"

            if not message:
                message = "Success"

            # Dialogs must be created from the Tk main loop
            app.root.after(0, lambda: Dialog.show_msgbox(title, message))

        # This used to run on the main thread, which froze the whole
        # window for as long as the program took to finish.
        threading.Thread(target=work, daemon=True).start()

    def run_shell(self, command: str) -> None:
        user_shell = utils.get_shell()
        self.run_async([user_shell, "-c", command], "Shell Output")

    def run_python(self, command: str) -> None:
        pcmd = "python3" if shutil.which("python3") else "python"
        self.run_async([pcmd, "-c", command], "Python Output")

    def shell_cmd(self, command: str) -> tuple[bool, str]:
        user_shell = utils.get_shell()
        cmds = [user_shell, "-c", command]

        result = subprocess.run(
            cmds,
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
        )

        if result.returncode != 0:
            return False, result.stderr

        return True, result.stdout.strip()


run = Run()
