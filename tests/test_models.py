from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.models import Models


class ModelsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.models = Models()

    def test_litellm_model_keeps_openrouter_prefix(self) -> None:
        model = self.models.get_litellm_model("openrouter/bytedance-seed/seedream-4.5")

        self.assertEqual(model, "openrouter/bytedance-seed/seedream-4.5")

    def test_litellm_model_adds_provider_for_short_model(self) -> None:
        model = self.models.get_litellm_model("gpt-image-2")

        self.assertEqual(model, "openai/gpt-image-2")


if __name__ == "__main__":
    unittest.main()
