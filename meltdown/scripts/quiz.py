import json
from typing import Any


def clean_json_response(raw: str) -> str:
    raw = raw.strip()

    if raw.startswith("```json"):
        raw = raw[7:]

    if raw.startswith("```"):
        raw = raw[3:]

    if raw.endswith("```"):
        raw = raw[:-3]

    return raw.strip()


def main(api: Any) -> None:
    theme = api.get_config("theme")
    covered_topics = []

    def incorrect():
        api.print("Incorrect!")
        api.command("theme", "red")
        api.sleep(500)
        api.command("theme", "grey")
        api.sleep(500)
        api.command("theme", "red")
        api.sleep(500)
        api.command("theme", theme)
        api.sleep(500)

    def correct():
        api.print("Correct!")
        api.command("theme", "green")
        api.sleep(500)
        api.command("theme", "grey")
        api.sleep(500)
        api.command("theme", "green")
        api.sleep(500)
        api.command("theme", theme)
        api.sleep(500)

    while True:
        api.print("Generating next question...")
        prompt = f"""
        You are a python programming quiz generator.
        Generate a multiple-choice question about Python programming.

        It must include a short code snippet as part of the question.

        Here are the topics we have already covered:
        {json.dumps(covered_topics)}

        Please pick a NEW topic that hasn't been covered yet.

        Respond with EXACTLY the following JSON format:
        {{
            "question": "The question text including the markdown ```python code snippet ```",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_index": 0,
            "topic": "the new topic"
        }}
        """

        response_raw = api.prompt(
            text=prompt,
            system="You are a strict JSON generator. Only output raw JSON.",
            background=True,
        )

        if not response_raw:
            api.print("Error: The AI failed to respond. Stopping.")
            break

        try:
            data = json.loads(clean_json_response(response_raw))
        except json.JSONDecodeError:
            api.print("Error: The AI failed to output valid JSON. Stopping.")
            break

        topic = data.get("topic", "unknown")
        covered_topics.append(topic)
        question = data.get("question", "")
        options = data.get("options", [])
        correct_index = data.get("correct_index", 0)
        api.print(f"**Topic**: {topic}\n\n{question}")
        choose_options = []

        def make_callback(res_str: str) -> Any:
            return lambda: res_str

        for i, opt in enumerate(options):
            if i == correct_index:
                choose_options.append((str(opt), make_callback("correct")))
            else:
                choose_options.append((str(opt), make_callback("incorrect")))

        choice = api.choose("Select an answer:", choose_options)

        if not choice or choice == "quit":
            api.print("Thanks for playing!")
            break

        if choice == "correct":
            correct()
        else:
            incorrect()
