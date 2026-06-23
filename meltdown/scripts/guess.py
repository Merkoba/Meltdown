from typing import Any


def main(api: Any) -> None:
    theme = api.get_config("theme")

    def incorrect():
        api.print("Wrong!")
        api.command("theme", "red")
        api.sleep(500)
        api.command("theme", "grey")
        api.sleep(500)
        api.command("theme", "red")
        api.sleep(500)
        api.command("theme", theme)
        api.sleep(500)
        pick()

    def correct():
        api.print("Correct!")
        api.command("theme", "green")
        api.sleep(500)
        api.command("theme", "grey")
        api.sleep(500)
        api.command("theme", "green")
        api.sleep(500)
        api.command("theme", theme)

        name = api.get_input("What is YOUR name?")

        res = api.prompt(
            f"Write a little greeting for {name}. Make it sound like you're a broken machine and some glitch happens and some random japanese ando ther weird unicode characters happen.",
            background=True,
        )

        api.print(res)

    def pick():
        api.choose(
            "What's my name?",
            [
                ("Tom", lambda: incorrect()),
                ("Melt", lambda: correct()),
                ("Winona", lambda: incorrect()),
                ("Fantano", lambda: incorrect()),
                ("Keanu", lambda: incorrect()),
            ],
        )

    pick()
