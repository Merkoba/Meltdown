import json
import sqlite3
from typing import Any
import pathlib


def load_database() -> Any:
    if pathlib.Path("game.sqlite").exists():
        conn = sqlite3.connect("game.sqlite")
        c = conn.cursor()

        c.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='game_state'"
        )

        if c.fetchone():
            c.execute("SELECT state_json FROM game_state LIMIT 1")
            row = c.fetchone()

            if row:
                conn.close()
                return json.loads(row[0])

        conn.close()

    return None


def save_database(data: Any) -> None:
    conn = sqlite3.connect("game.sqlite")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS game_state (
            id INTEGER PRIMARY KEY,
            state_json TEXT
        )
    """)

    c.execute("DELETE FROM game_state")
    c.execute("INSERT INTO game_state (state_json) VALUES (?)", (json.dumps(data),))
    conn.commit()
    conn.close()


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
    data = load_database()

    if data:
        options = [("Continue", lambda: "continue"), ("New Game", lambda: "new")]
        choice = api.choose("A saved game was found.", options)

        if choice == "new":
            data = None
        elif not choice:
            return

    if not data:
        api.print("Starting a new game...")

        description = api.get_input(
            "Describe the type of game you want to play (e.g. sci-fi horror, cozy fantasy)"
        )

        if not description:
            return

        title = api.get_input("What's the title of this game?")

        if not title:
            return

        name = api.get_input("What's your character's name?")

        if not name:
            return

        data = {
            "description": description,
            "title": title,
            "name": name,
            "facts": {},
            "interactions": [],
            "last_answer": "",
            "preamble": "This is a dynamic, highly immersive text adventure game.\nYou adapt to the player's choices to craft an unpredictable, engaging narrative.\nThe Game Master tracks the world state and facts, while the Storyteller weaves rich, evocative prose. Don't make the chapters too long, keep them around 1-2 paragraphs.",
        }

        save_database(data)

    game_loop(api, data)


def game_loop(api: Any, data: dict) -> None:
    while True:
        is_first_turn = len(data["interactions"]) == 0

        if is_first_turn:
            gm_prompt = f"""
            {data["preamble"]}
            You are the Game Master.

            Title of the game: {data["title"]}
            Setting/Description: {data["description"]}
            Player Name: {data["name"]}

            Set up the initial world state and facts. Be creative and introduce a compelling hook or conflict.
            Provide an array of 2 to 4 interesting 'options' for the player's first action.
            Make sure to format your output EXACTLY as the following JSON without any extra text:
            {{
                "fact_updates": [{{"key": "location", "value": "a mysterious forest"}}],
                "options": ["Look around", "Call for help"]
            }}
            """
        else:
            gm_prompt = f"""
            {data["preamble"]}
            You are the Game Master.
            Current Facts: {json.dumps(data["facts"])}
            Recent History: {json.dumps(data["interactions"][-3:])}
            Player Action: {data["last_answer"]}

            Analyze the player's action and update the facts of the world accordingly.
            Provide an array of 2 to 4 interesting 'options' that represent distinct approaches or choices for the player's next action.
            Make sure to format your output EXACTLY as the following JSON without any extra text:
            {{
                "fact_updates": [{{"key": "time", "value": "night"}}],
                "options": ["Option 1", "Option 2"]
            }}
            """

        gm_response_raw = api.prompt(
            text=gm_prompt,
            system="You are the Game Master. Only output raw JSON.",
            background=True,
        )

        if not gm_response_raw:
            api.print("Error: The Game Master failed to respond. Stopping.")
            break

        gm_data: dict[str, Any] = {}

        try:
            gm_data = json.loads(clean_json_response(gm_response_raw))
        except json.JSONDecodeError:
            api.print("Error: The Game Master failed to output valid JSON. Stopping.")
            break

        for update in gm_data.get("fact_updates", []):
            data["facts"][update["key"]] = update["value"]

        if is_first_turn:
            story_prompt = f"""
            {data["preamble"]}
            You are the Storyteller.
            Title: {data["title"]}
            Player Name: {data["name"]}
            World Facts: {json.dumps(data["facts"])}

            Write the vivid, engaging opening paragraph of the adventure. Establish the atmosphere, describe the immediate surroundings, and set up the initial situation for the player. Speak in the second person ("You are...").
            """
        else:
            story_prompt = f"""
            {data["preamble"]}
            You are the Storyteller.
            World Facts: {json.dumps(data["facts"])}
            Recent History: {json.dumps(data["interactions"][-3:])}
            Player Action: {data["last_answer"]}

            Write the next paragraph of the adventure based on the facts and the player's action. Be highly descriptive, evoke the senses, and dynamically advance the narrative based on their choice. Keep the pacing tight and exciting. Speak in the second person ("You...").
            """

        story_prose = api.prompt(
            text=story_prompt,
            system="You are the Storyteller. Write evocative prose.",
            background=True,
        )

        if not story_prose:
            api.print("Error: The Storyteller failed to respond. Stopping.")
            break

        api.print(story_prose)

        data["interactions"].append(
            {"action": data["last_answer"], "prose": story_prose}
        )

        save_database(data)
        options = gm_data.get("options", ["Continue"])

        def make_callback(opt_text: str) -> Any:
            return lambda: opt_text

        choose_options = [(opt, make_callback(opt)) for opt in options]
        choice = api.choose("What do you do?", choose_options)

        if not choice:
            api.print("Game ended by the player.")
            break

        data["last_answer"] = choice
