from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.formats import formats
from meltdown.session import Conversation, Item


def make_conversation() -> Conversation:
    conversation = Conversation("test", "Test")

    conversation.items.append(
        Item.from_dict(
            {
                "user": "first prompt",
                "ai": "first answer",
                "files": [],
                "model": "first-model",
            }
        )
    )

    conversation.items.append(
        Item.from_dict(
            {
                "user": "second prompt",
                "ai": "second answer",
                "files": ["second.txt"],
                "model": "second-model",
            }
        )
    )

    return conversation


class FormatsTest(unittest.TestCase):
    def test_raw_output_honors_item_mode(self) -> None:
        conversation = make_conversation()

        text = formats.get_raw(conversation, mode="last")

        self.assertNotIn("first prompt", text)
        self.assertNotIn("first answer", text)
        self.assertIn("second prompt", text)
        self.assertIn("second answer", text)

    def test_text_output_keeps_file_flag_across_items(self) -> None:
        conversation = make_conversation()

        text = formats.to_text(conversation, avatars=False, generic=True, files=True)

        self.assertIn("File: second.txt", text)

    def test_markdown_keeps_user_thinking_tags_when_stripping_ai_thoughts(self) -> None:
        conversation = Conversation("test", "Test")

        conversation.items.append(
            Item.from_dict(
                {
                    "user": "<think>literal user text</think> visible prompt",
                    "ai": "<think>hidden ai text</think> visible answer",
                    "files": [],
                    "model": "test-model",
                }
            )
        )

        text = formats.to_markdown(
            conversation,
            avatars=False,
            generic=True,
            include_thoughts=False,
        )

        # User tags are kept but escaped with a zero-width space so the
        # markdown renderer doesn't treat them as AI thinking blocks.
        self.assertIn("<\u200bthink>literal user text<\u200b/think>", text)
        self.assertNotIn("hidden ai text", text)
        self.assertIn("visible answer", text)


if __name__ == "__main__":
    unittest.main()
