from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.args import args
from meltdown.config import config
from meltdown.fragments import fragments
from meltdown.system_prompt import system_prompt
from meltdown.job import Job


class FragmentsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.old_fragments = config.get("fragments")
        self.old_system = config.get("system")
        self.old_expand = args.expand_prompt_fragments
        args.expand_prompt_fragments = True
        config.set("fragments", "[[code]]\nsnake_case_function()\n[[rules]]\nBe concise.")
        config.set("system", "Default system prompt.")

    def tearDown(self) -> None:
        config.set("fragments", self.old_fragments)
        config.set("system", self.old_system)
        args.expand_prompt_fragments = self.old_expand

    def test_fragment_replace_in_place(self) -> None:
        prompt = "Please write {{code}} here"
        result = fragments.replace(prompt)
        self.assertEqual(result, "Please write snake_case_function() here")

    def test_fragment_replace_with_spaces(self) -> None:
        prompt = "Please write {{ code }} here"
        result = fragments.replace(prompt)
        self.assertEqual(result, "Please write snake_case_function() here")

    def test_fragment_not_found_stays_intact(self) -> None:
        prompt = "Please write {{unknown}} here"
        result = fragments.replace(prompt)
        self.assertEqual(result, "Please write {{unknown}} here")

    def test_system_prompt_does_not_contain_prompt_fragments(self) -> None:
        sys = system_prompt.get_system()
        self.assertEqual(sys, "Default system prompt.")
        self.assertNotIn("snake_case_function()", sys)

    def test_job_prepares_prompt_text_with_fragments(self) -> None:
        job = Job("test-tab", {"text": "Run {{code}} now"}, "test-model")
        self.assertEqual(job.prompt_text, "Run snake_case_function() now")

    def test_job_prepares_system_prompt_with_fragments(self) -> None:
        job = Job(
            "test-tab", {"system": "System instructions: {{rules}}"}, "test-model"
        )
        self.assertEqual(job.system, "System instructions: Be concise.")

    def test_expand_prompt_fragments_arg_exists_and_defaults_to_true(self) -> None:
        self.assertTrue(args.expand_prompt_fragments)

    def test_job_prepares_prompt_text_with_raw_user_when_expand_is_false(self) -> None:
        args.expand_prompt_fragments = False
        job = Job("test-tab", {"text": "Run {{code}} now"}, "test-model")
        self.assertEqual(job.prompt_text, "Run snake_case_function() now")
        self.assertEqual(job.prompt_user, "Run {{code}} now")


if __name__ == "__main__":
    unittest.main()
