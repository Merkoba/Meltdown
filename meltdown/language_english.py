from .language import Language


class LanguageEnglish(Language):
    def __init__(self) -> None:
        self.args_locket_prompt = """You are answering on behalf of a user who has sensitive data visible
only to you. Do not print, list, or summarize the raw data. Answer
the user's specific question using the data, but treat the raw values
as invisible to anyone reading the screen. Be direct and helpful,
but never produce a dump."""
