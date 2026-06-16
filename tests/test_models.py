from __future__ import annotations

# Standard
import unittest

# Modules
from meltdown.config import config
from meltdown.models import Models
from meltdown.utils import utils


class ModelsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.models = Models()
        self.original_parameters = config.parameters

    def tearDown(self) -> None:
        config.parameters = self.original_parameters

    def test_litellm_model_keeps_openrouter_prefix(self) -> None:
        model = self.models.get_litellm_model("openrouter/bytedance-seed/seedream-4.5")

        self.assertEqual(model, "openrouter/bytedance-seed/seedream-4.5")

    def test_litellm_model_adds_provider_for_short_model(self) -> None:
        model = self.models.get_litellm_model("gpt-image-2")

        self.assertEqual(model, "openai/gpt-image-2")

    def test_parse_parameters_reads_toml_values(self) -> None:
        config.parameters = """
            top_p = 0.9
            top_k = 40
            style = "fast"
            reasoning = true
            stop = ["one", "two"]
            options = { effort = "high" }
        """

        parameters = utils.parse_values(config.parameters)

        self.assertEqual(parameters["top_p"], 0.9)
        self.assertEqual(parameters["top_k"], 40)
        self.assertEqual(parameters["style"], "fast")
        self.assertEqual(parameters["reasoning"], True)
        self.assertEqual(parameters["stop"], ["one", "two"])
        self.assertEqual(parameters["options"], {"effort": "high"})

    def test_parse_parameters_reads_toml_tables(self) -> None:
        config.parameters = """
            [metadata]
            user = "local"
            count = 2
        """

        parameters = utils.parse_values(config.parameters)

        self.assertEqual(parameters, {"metadata": {"user": "local", "count": 2}})


if __name__ == "__main__":
    unittest.main()
