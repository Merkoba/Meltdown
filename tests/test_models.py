from __future__ import annotations

# Standard
import json
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# Modules
from meltdown.models import Job, Models
from meltdown.paths import paths


def tool_call(name: str, arguments: str, call_id: str = "") -> SimpleNamespace:
    function = SimpleNamespace(name=name, arguments=arguments)
    return SimpleNamespace(id=call_id, function=function)


def response(
    content: str = "",
    tool_calls: list[SimpleNamespace] | None = None,
    reasoning_content: str = "",
) -> SimpleNamespace:
    message = SimpleNamespace(
        content=content,
        tool_calls=tool_calls,
        reasoning_content=reasoning_content,
    )
    choice = SimpleNamespace(message=message)
    return SimpleNamespace(model="test-response-model", choices=[choice])


class ModelsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.models = Models()

    def test_hidden_thinking_tags_can_span_chunks(self) -> None:
        visible = []
        in_block = False
        pending = ""

        for chunk in ["before <thi", "nk>secret</th", "ink> after"]:
            text, in_block, pending = self.models.filter_hidden_thinking(
                chunk, in_block, pending
            )
            visible.append(text)

        text, in_block, pending = self.models.filter_hidden_thinking(
            "", in_block, pending, final=True
        )
        visible.append(text)

        self.assertEqual("".join(visible), "before  after")
        self.assertFalse(in_block)
        self.assertEqual(pending, "")

    def test_memory_paths_cannot_escape_memory_directory(self) -> None:
        has_memories = hasattr(paths, "memories")
        original_memories = getattr(paths, "memories", Path())

        with tempfile.TemporaryDirectory() as temp_dir:
            paths.memories = Path(temp_dir)

            try:
                self.assertIsNone(self.models.memory_path("../outside.txt"))
                self.assertIsNotNone(self.models.memory_path("notes/todo.txt"))
            finally:
                if has_memories:
                    paths.memories = original_memories
                else:
                    del paths.memories

    def test_generation_config_always_streams(self) -> None:
        with patch("meltdown.models.config.stream", "no", create=True):
            gen_config = self.models.get_gen_config(
                [{"role": "user", "content": "hello"}],
                "gpt-test",
            )

        self.assertTrue(gen_config["stream"])

    def test_title_generation_loads_key_for_title_model(self) -> None:
        job = Job("tab", {"text": "Title this conversation"}, "gemini-test")
        completion_response = response("A Useful Title")

        with patch("meltdown.models.args.title_model", "gpt-5-nano"):
            with patch.object(
                self.models, "get_api_keys", return_value=True
            ) as get_api_keys:
                with patch.object(
                    self.models,
                    "get_gen_config",
                    return_value={"model": "openai/gpt-5-nano"},
                ):
                    with patch(
                        "litellm.completion", return_value=completion_response
                    ) as completion:
                        with patch(
                            "meltdown.models.app.root", create=True
                        ) as root:
                            self.models.generate_title("tab", job, job.model)

        get_api_keys.assert_called_once_with(
            job, "gpt-5-nano", show_error=False
        )
        completion.assert_called_once()
        root.after.assert_called_once()

    def test_title_generation_skips_model_without_api_key(self) -> None:
        job = Job("tab", {"text": "Title this conversation"}, "gemini-test")

        with patch("meltdown.models.args.title_model", "gpt-5-nano"):
            with patch.object(
                self.models, "get_api_keys", return_value=False
            ) as get_api_keys:
                with patch("litellm.completion") as completion:
                    self.models.generate_title("tab", job, job.model)

        get_api_keys.assert_called_once_with(
            job, "gpt-5-nano", show_error=False
        )
        completion.assert_not_called()

    def test_tool_follow_up_preserves_messages_and_pairs_unknown_calls(self) -> None:
        base_messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "history"},
            {"role": "assistant", "content": "previous answer"},
            {"role": "user", "content": "current prompt with file context"},
        ]
        calls = {
            "0": {
                "id": "",
                "type": "function",
                "function": {"name": "missing_tool", "arguments": "{}"},
            }
        }
        job = Job("tab", {"text": "current prompt"}, "gpt-test")
        stop_event = threading.Event()

        def get_gen_config(messages, model, tab_id=None, prompt=None):
            return {"messages": messages, "model": model, "stream": False}

        with patch.object(
            self.models, "get_gen_config", side_effect=get_gen_config
        ):
            with patch("meltdown.tools.display"):
                with patch(
                    "litellm.completion", return_value=response("done")
                ) as completion:
                    result, response_models, _ = self.models.handle_tool_calls(
                        calls, job, base_messages, stop_event
                    )

        sent_messages = completion.call_args.kwargs["messages"]
        assistant_call = sent_messages[len(base_messages)]
        tool_result = sent_messages[len(base_messages) + 1]

        self.assertEqual(sent_messages[: len(base_messages)], base_messages)
        self.assertEqual(
            assistant_call["tool_calls"][0]["id"], tool_result["tool_call_id"]
        )
        self.assertIn("Unknown tool", tool_result["content"])
        self.assertEqual(result, "done")
        self.assertEqual(response_models, {"test-response-model"})

    def test_tool_follow_up_preserves_streamed_thinking_context_once(self) -> None:
        base_messages = [{"role": "user", "content": "search"}]
        calls = {
            "0": {
                "id": "search-call",
                "type": "function",
                "function": {"name": "web_search", "arguments": '{"query": "x"}'},
            }
        }
        job = Job("tab", {"text": "search"}, "gpt-test")
        stop_event = threading.Event()

        def get_gen_config(messages, model, tab_id=None, prompt=None):
            return {"messages": messages, "model": model, "stream": False}

        with patch.object(
            self.models, "get_gen_config", side_effect=get_gen_config
        ):
            with patch.object(self.models, "execute_tool_call", return_value="result"):
                with patch("meltdown.tools.display"):
                    with patch(
                        "litellm.completion", return_value=response("done")
                    ) as completion:
                        result, response_models, _ = self.models.handle_tool_calls(
                            calls,
                            job,
                            base_messages,
                            stop_event,
                            content="<think>\nhidden work\n</think>\nI should search.",
                        )

        sent_messages = completion.call_args.kwargs["messages"]
        assistant_call = sent_messages[len(base_messages)]

        self.assertEqual(
            assistant_call["content"],
            "<think>\nhidden work\n</think>\nI should search.",
        )
        self.assertNotIn("reasoning_content", assistant_call)
        self.assertEqual(result, "done")
        self.assertEqual(response_models, {"test-response-model"})

    def test_custom_tools_remain_available_in_follow_up_iterations(self) -> None:
        results = []

        def custom_tool(value: int) -> str:
            results.append(value)
            return json.dumps({"value": value})

        initial_calls = {
            "0": {
                "id": "initial",
                "type": "function",
                "function": {
                    "name": "custom_tool",
                    "arguments": '{"value": 1}',
                },
            }
        }
        follow_up_call = tool_call("custom_tool", '{"value": 2}', "follow-up")
        responses = [
            response(tool_calls=[follow_up_call]),
            response("finished"),
        ]
        job = Job(
            "tab",
            {
                "text": "run tools",
                "custom_toolfuncs": {"custom_tool": custom_tool},
            },
            "gpt-test",
        )
        stop_event = threading.Event()

        def get_gen_config(messages, model, tab_id=None, prompt=None):
            return {"messages": messages, "model": model, "stream": False}

        with patch.object(
            self.models, "get_gen_config", side_effect=get_gen_config
        ):
            with patch("meltdown.tools.display"):
                with patch("litellm.completion", side_effect=responses):
                    result, response_models, _ = self.models.handle_tool_calls(
                        initial_calls,
                        job,
                        [{"role": "user", "content": "run tools"}],
                        stop_event,
                    )

        self.assertEqual(results, [1, 2])
        self.assertEqual(result, "finished")
        self.assertEqual(response_models, {"test-response-model"})


if __name__ == "__main__":
    unittest.main()
