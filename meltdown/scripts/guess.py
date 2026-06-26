from typing import Any


def main(api: Any) -> None:
    theme = api.get_config("theme")
    delay = 350

    def incorrect():
        api.print("Wrong!")
        api.command("theme", "red")
        api.sleep(delay)
        api.command("theme", "grey")
        api.sleep(delay)
        api.command("theme", "red")
        api.sleep(delay)
        api.command("theme", theme)
        api.sleep(delay)
        pick()

    def correct():
        api.print("Correct!")
        api.command("theme", "green")
        api.sleep(delay)
        api.command("theme", "grey")
        api.sleep(delay)
        api.command("theme", "green")
        api.sleep(delay)
        api.command("theme", theme)

    def pick():
        ans = api.choose(
            "What's my name?",
            [
                ("Tom", "incorrect"),
                ("Melt", "correct"),
                ("Winona", "incorrect"),
                ("Fantano", "incorrect"),
                ("Keanu", "incorrect"),
            ],
        )

        if ans == "correct":
            correct()
        elif ans == "incorrect":
            incorrect()

    pick()
