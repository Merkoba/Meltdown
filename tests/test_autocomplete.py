from __future__ import annotations

# Standard
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

# Modules
from meltdown.args import args
from meltdown.autocomplete import AutoComplete
from meltdown.inputcontrol import InputBox, inputcontrol
from meltdown.scripts import Scripts


class FakeInputBox(InputBox):
    def __init__(self, text: str = "") -> None:
        self.text = text
        self.cursor = len(text)

    def index(self, index: Any) -> str:
        return f"1.{self.cursor}"

    def get(self, *args: Any, **kwargs: Any) -> str:
        return self.text

    def get_text(self) -> str:
        return self.text

    def delete_text(self, start: int, chars: int) -> None:
        self.text = self.text[:start] + self.text[start + chars :]

        if self.cursor > start:
            self.cursor = max(start, self.cursor - chars)

    def insert_text(
        self,
        text: str,
        check_placeholder: bool = True,
        index: int = -1,
        add_space: bool = False,
    ) -> None:
        if index < 0:
            index = self.cursor

        at_end = index == len(self.text)

        if at_end and add_space and text and (text[-1] != " "):
            text += " "

        self.text = self.text[:index] + text + self.text[index:]
        new_cursor = index + len(text)

        if add_space and (not at_end):
            if (new_cursor < len(self.text)) and (self.text[new_cursor] == " "):
                new_cursor += 1

        self.cursor = new_cursor


class ScriptAutoCompleteTest(unittest.TestCase):
    def setUp(self) -> None:
        self.old_prefix = args.command_prefix
        self.old_andchar = args.andchar
        self.old_autocomplete = list(inputcontrol.autocomplete)
        args.command_prefix = "/"
        args.andchar = "&"
        inputcontrol.autocomplete = ["gamma", "globalword", "mpv_extra"]

    def tearDown(self) -> None:
        args.command_prefix = self.old_prefix
        args.andchar = self.old_andchar
        inputcontrol.autocomplete = self.old_autocomplete

    def test_get_detected_scripts_scans_recursively_and_skips_ignored_dirs(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            user_dir = root / "user_scripts"
            local_dir = root / ".scripts"
            builtin_dir = root / "builtin_scripts"

            (user_dir / "nested" / "deep").mkdir(parents=True)
            (user_dir / "nested" / "venv" / "lib").mkdir(parents=True)
            (user_dir / "__pycache__").mkdir(parents=True)
            (user_dir / ".hidden").mkdir(parents=True)
            (local_dir / "tools").mkdir(parents=True)
            (builtin_dir / "mpv").mkdir(parents=True)

            (user_dir / "alpha.py").write_text("def main(api): pass\n")
            (user_dir / "nested" / "deep" / "beta.py").write_text(
                "def main(api): pass\n"
            )
            (user_dir / "nested" / "venv" / "lib" / "ignored_venv.py").write_text("")
            (user_dir / "__pycache__" / "ignored_cache.py").write_text("")
            (user_dir / ".hidden" / "ignored_hidden.py").write_text("")
            (user_dir / "__init__.py").write_text("")
            (user_dir / "notes.txt").write_text("")
            (local_dir / "tools" / "local_tool.py").write_text("")
            (builtin_dir / "mpv" / "mpv.py").write_text("")
            (builtin_dir / "alpha.py").write_text("")

            mgr = Scripts()

            with patch.object(
                mgr, "get_script_dirs", return_value=[user_dir, local_dir, builtin_dir]
            ):
                detected = mgr.get_detected_scripts(force=True)

            self.assertEqual(detected, ["alpha", "beta", "local_tool", "mpv"])

    def test_get_script_path_and_is_script_skip_ignored_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            user_dir = root / "user_scripts"
            (user_dir / "nested" / "venv" / "lib").mkdir(parents=True)
            (user_dir / "nested" / "sub").mkdir(parents=True)
            (user_dir / ".hidden").mkdir(parents=True)

            venv_file = user_dir / "nested" / "venv" / "lib" / "helper.py"
            hidden_file = user_dir / ".hidden" / "secret.py"
            dunder_file = user_dir / "__init__.py"
            real_file = user_dir / "nested" / "sub" / "runner.py"

            venv_file.write_text("")
            hidden_file.write_text("")
            dunder_file.write_text("")
            real_file.write_text("")

            mgr = Scripts()
            self.assertIsNone(mgr.get_script_path("helper", user_dir))
            self.assertIsNone(mgr.get_script_path("secret", user_dir))
            self.assertIsNone(mgr.get_script_path("__init__", user_dir))
            self.assertEqual(mgr.get_script_path("runner", user_dir), real_file)

            with patch.object(mgr, "get_script_dirs", return_value=[user_dir]):
                self.assertFalse(mgr.is_script(str(venv_file)))
                self.assertFalse(mgr.is_script(str(hidden_file)))
                self.assertFalse(mgr.is_script(str(dunder_file)))
                self.assertTrue(mgr.is_script(str(real_file)))

    def test_get_detected_scripts_uses_cache_until_ttl_or_clear(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "first.py").write_text("")
            mgr = Scripts()
            mgr.detected_scripts_ttl = 10.0

            with patch.object(mgr, "get_script_dirs", return_value=[folder]):
                with patch("meltdown.scripts.time.monotonic", return_value=100.0):
                    self.assertEqual(mgr.get_detected_scripts(), ["first"])

                (folder / "second.py").write_text("")

                with patch("meltdown.scripts.time.monotonic", return_value=105.0):
                    self.assertEqual(mgr.get_detected_scripts(), ["first"])

                with patch("meltdown.scripts.time.monotonic", return_value=111.0):
                    self.assertEqual(mgr.get_detected_scripts(), ["first", "second"])

                (folder / "third.py").write_text("")
                mgr.clear_detected_cache()

                with patch("meltdown.scripts.time.monotonic", return_value=112.0):
                    self.assertEqual(
                        mgr.get_detected_scripts(), ["first", "second", "third"]
                    )

    def test_script_autocomplete_only_matches_detected_scripts(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        ac.registered_words = ["gorilla", "gopher"]
        widget = FakeInputBox("/script g")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["aur", "game", "gen", "mpv"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script game ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script gen ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script game ")

    def test_script_autocomplete_with_trailing_space_cycles_all_scripts(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        widget = FakeInputBox("/script ")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["aur", "mpv"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script aur ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script mpv ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script aur ")

    def test_script_autocomplete_does_not_fallback_when_no_script_matches(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        ac.registered_words = ["globalword"]
        widget = FakeInputBox("/script glo")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["aur", "game", "mpv"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script glo")
            self.assertEqual(ac.matches, [])

    def test_script_autocomplete_chained_command(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        widget = FakeInputBox("/tab 2 & /script m")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["aur", "mpv"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/tab 2 & /script mpv ")

    def test_script_argument_after_script_name_uses_normal_autocomplete(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        ac.registered_words = ["globalword"]
        widget = FakeInputBox("/script mpv glo")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["aur", "mpv"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script mpv globalword ")

    def test_script_autocomplete_exact_match_cycles_cleanly(self) -> None:
        ac = AutoComplete()
        ac.loaded_registered_words = True
        widget = FakeInputBox("/script mpv")

        with patch(
            "meltdown.scripts.scripts.get_detected_scripts",
            return_value=["mpv", "mpv2"],
        ):
            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script mpv2 ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script mpv ")

            ac.do_check(widget=widget)
            self.assertEqual(widget.text, "/script mpv2 ")


if __name__ == "__main__":
    unittest.main()
