from __future__ import annotations

# Standard
import subprocess

# Modules
from .args import args
from .utils import utils
from .dialogs import Dialog
from .formats import formats


class Run:
    def run_shell(self, command: str) -> None:
        user_shell = utils.get_shell()
        cmds = [user_shell, "-c", command]
        result = subprocess.run(cmds, capture_output=True, text=True, check=False)
        message = result.stdout if result.returncode == 0 else result.stderr
        message = message.strip()

        if not message:
            message = "Success"

        Dialog.show_msgbox("Shell Output", message)

    def run_python(self, command: str) -> None:
        try:
            subprocess.run(
                ["python3", "--version"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            pcmd = "python3"
        except FileNotFoundError:
            pcmd = "python"

        cmds = [pcmd, "-c", command]
        result = subprocess.run(cmds, capture_output=True, text=True, check=False)
        message = result.stdout if result.returncode == 0 else result.stderr
        message = message.strip()

        if not message:
            message = "Success"

        Dialog.show_msgbox("Python Output", message)

    def shell_cmd(self, command: str) -> tuple[bool, str]:
        user_shell = utils.get_shell()
        cmds = [user_shell, "-c", command]
        result = subprocess.run(cmds, capture_output=True, text=True, check=False)

        if result.returncode != 0:
            return False, result.stderr

        return True, result.stdout.strip()


run = Run()
