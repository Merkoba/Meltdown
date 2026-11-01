from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.args import args
from meltdown.commands import Commands
from meltdown.utils import utils


class CommandsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.commands = Commands()
        self.old_prefix = args.command_prefix
        self.old_andchar = args.andchar

    def tearDown(self) -> None:
        args.command_prefix = self.old_prefix
        args.andchar = self.old_andchar

    def set_parser(self, prefix: str, andchar: str) -> None:
        args.command_prefix = prefix
        args.andchar = andchar
        clean_prefix = utils.escape_regex(prefix)
        clean_andchar = utils.escape_regex(andchar)
        self.commands.cmd_pattern = rf"{clean_andchar}(?=\s+{clean_prefix}\w+)"

    def test_is_command_uses_full_prefix(self) -> None:
        self.set_parser("//", "&")

        self.assertFalse(self.commands.is_command("/clear"))
        self.assertTrue(self.commands.is_command("//"))
        self.assertTrue(self.commands.is_command("//clear"))

    def test_exec_keeps_command_after_multi_character_prefix(self) -> None:
        self.set_parser("//", "&")

        result = self.commands.exec("//clear now &  //next later")

        self.assertTrue(result)
        self.assertEqual(len(self.commands.queues), 1)
        self.assertEqual(self.commands.queues[0].items[0].cmd, "clear")
        self.assertEqual(self.commands.queues[0].items[0].argument, "now")
        self.assertEqual(self.commands.queues[0].items[1].cmd, "next")
        self.assertEqual(self.commands.queues[0].items[1].argument, "later")

    def test_is_command_multiline(self) -> None:
        self.set_parser("/", "&")
        self.assertTrue(self.commands.is_command("/image prompt\nwith multiple lines"))
        self.assertTrue(self.commands.is_command("/image\nprompt on newline"))
        self.assertFalse(self.commands.is_command("prompt\n/image middle"))
        self.assertFalse(self.commands.is_command("/\nprompt"))

    def test_exec_multiline(self) -> None:
        self.set_parser("/", "&")
        result = self.commands.exec("/image prompt line 1\nprompt line 2")
        self.assertTrue(result)
        self.assertEqual(len(self.commands.queues), 1)
        self.assertEqual(self.commands.queues[0].items[0].cmd, "image")

        self.assertEqual(
            self.commands.queues[0].items[0].argument, "prompt line 1\nprompt line 2"
        )

    def test_exec_multiline_chained(self) -> None:
        self.set_parser("/", "&")
        result = self.commands.exec("/image prompt\nline 2 & /tab 2")
        self.assertTrue(result)
        self.assertEqual(len(self.commands.queues), 1)
        self.assertEqual(self.commands.queues[0].items[0].cmd, "image")
        self.assertEqual(self.commands.queues[0].items[0].argument, "prompt\nline 2")
        self.assertEqual(self.commands.queues[0].items[1].cmd, "tab")
        self.assertEqual(self.commands.queues[0].items[1].argument, "2")

    def test_split_command(self) -> None:
        self.set_parser("/", "&")
        self.commands.commands["image"] = {}
        cmd, arg = self.commands.split_command("/image line 1\nline 2")
        self.assertEqual(cmd, "image")
        self.assertEqual(arg, "line 1\nline 2")
        cmd_empty, arg_empty = self.commands.split_command("/")
        self.assertEqual(cmd_empty, "")
        self.assertIsNone(arg_empty)


if __name__ == "__main__":

    unittest.main()
