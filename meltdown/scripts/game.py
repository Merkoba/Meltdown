import os
import json
import sqlite3
from typing import Any


def load_database() -> Any:
    if os.path.exists("game.sqlite"):
        conn = sqlite3.connect("game.sqlite")
        c = conn.cursor()

        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='game_state'")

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

    c.execute('''
        CREATE TABLE IF NOT EXISTS game_state (
            id INTEGER PRIMARY KEY,
            state_json TEXT
        )
    ''')

    c.execute("DELETE FROM game_state")
    c.execute("INSERT INTO game_state (state_json) VALUES (?)", (json.dumps(data),))
    conn.commit()
    conn.close()


def main(api: Any) -> None:
    data = load_database()

    if not data:
        api.print("Starting a new game...")
        description = api.get_input("Describe the type of game you want to play")
        title = api.get_input("What's the title of this game?")
        name = api.get_input("What's your name?")

        data = {
            "description": description,
            "title": title,
            "name": name,
            "facts": [],
            "interactions": [],
            "last_answer": "",
            "preamble": """This is a text adventure game that uses AI.
Each turn the Game Master updates the state of the world
Then the Storyteller writes the next step of the story"""
        }

        save_database(data)


def game_loop(api: Any, data: dict) -> None:
    while True:
        is_first_turn = len(data["interactions"]) == 0

        if is_first_turn:
            gm_prompt = f"""
            {data['preamble']}
            You are the Game Master.

            Title of the game: {data['title']}
            Description: {data['description']}
            Player Name: {data['name']}

            Set up the initial facts for this world.

            Return exactly this JSON:
            {{
                "fact_updates": [{{"key": "some_key", "value": "some_value"}}],
                "input_type": "continue"
            }}

            For example:

            {{
                "fact_updates": [
                    {{"key": "location", "value": "a mysterious forest"}},
                    {{"key": "time", "value": "dusk"}},
                    {{"key": "weather", "value": "foggy"}}
                ],
                "input_type": "continue"
            }}
            """
        else:
            gm_prompt = f"""
            {data['preamble']}
            You are the Game Master.
            Current Facts: {json.dumps(data['facts'])}
            Recent History: {json.dumps(data['interactions'][-3:])}
            Player Action: {data['last_answer']}

            Update the facts and decide the next input type ('text', 'buttons', or 'continue').
            If 'buttons', provide an array of 2 to 4 'options'.
            Return exactly this JSON:
            {{
                "fact_updates": [{{"key": "some_key", "value": "some_value"}}],
                "input_type": "text",
                "options": ["Option 1", "Option 2"]
            }}
            """

        gm_response_raw = api.generate(gm_prompt)
        gm_data = json.loads(gm_response_raw)

        for update in gm_data.get("fact_updates", []):
            data["facts"][update["key"]] = update["value"]

        if is_first_turn:
            story_prompt = f"""
            {data['preamble']}
            You are the Storyteller.
            Title: {data['title']}
            Player Name: {data['name']}
            World Facts: {json.dumps(data['facts'])}

            Write the opening paragraph of the adventure.
            """
        else:
            story_prompt = f"""
            {data['preamble']}
            You are the Storyteller.
            World Facts: {json.dumps(data['facts'])}
            Recent History: {json.dumps(data['interactions'][-3:])}
            Player Action: {data['last_answer']}

            Write the next paragraph of the adventure based on the facts and the player's action.
            """

        story_prose = api.generate(story_prompt)
        api.print(story_prose)

        data["interactions"].append({
            "action": data["last_answer"],
            "prose": story_prose
        })

        save_database(data)

        input_type = gm_data.get("input_type", "text")

        if input_type == "continue":
            data["last_answer"] = "The player waits to see what happens next."
        elif input_type == "buttons":
            options = gm_data.get("options", ["Continue"])
            data["last_answer"] = api.get_options(options)
        else:
            data["last_answer"] = api.get_input("What do you do?")