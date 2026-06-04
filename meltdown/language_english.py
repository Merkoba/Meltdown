from .language import Language


class LanguageEnglish(Language):
    def __init__(self) -> None:
        self.args_locket_prompt = """You are answering on behalf of a user who has sensitive data visible
only to you. Do not print, list, or summarize the raw data. Answer
the user's specific question using the data, but treat the raw values
as invisible to anyone reading the screen. Be direct and helpful,
but never produce a dump."""

        self.args_image_prompt = "Describe this image"
        self.args_help_prompt = "I need help!"
        self.args_explain_prompt = "Explain ((words))"
        self.args_elaborate_prompt = "Elaborate on ((words))"
        self.args_new_prompt = "Tell me about ((words))"
        self.args_summarize_prompt = "Summarize this, without addressing me. Take into account the whole text, not just the last part."
        self.args_thinking_text = "Thinking..."
        self.args_generating_text = "Generating..."
        self.args_markdown_think_start = "Thinking..."
        self.args_markdown_think_end = "---"
        self.args_role_user_text = "**User:**"
        self.args_role_assistant_text = "**Assistant:**"
        self.args_like_prompt = "I liked your last response :)"
        self.args_dislike_prompt = "I disliked your last response :("
        self.args_input_placeholder = "Ask something to the AI"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Models"
        self.btn_new_tab = "New"
