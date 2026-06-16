from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.args import args
from meltdown.widgets import Widgets


class WidgetsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.old_prefix = args.command_prefix

    def tearDown(self) -> None:
        args.command_prefix = self.old_prefix

    def test_command_name_removes_exact_prefix_only(self) -> None:
        args.command_prefix = "ab"

        self.assertEqual(Widgets().command_name("abbanana now"), "banana")  # noqa: PT009


if __name__ == "__main__":
    unittest.main()
