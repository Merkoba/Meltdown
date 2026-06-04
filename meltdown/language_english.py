from .language import Language


class LanguageEnglish(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """You are answering on behalf of a user who has sensitive data visible
only to you. Do not print, list, or summarize the raw data. Answer
the user's specific question using the data, but treat the raw values
as invisible to anyone reading the screen. Be direct and helpful,
but never produce a dump."""

        self.arg_image_prompt = "Describe this image"
        self.arg_help_prompt = "I need help!"
        self.arg_explain_prompt = "Explain ((words))"
        self.arg_elaborate_prompt = "Elaborate on ((words))"
        self.arg_new_prompt = "Tell me about ((words))"
        self.arg_summarize_prompt = "Summarize this, without addressing me. Take into account the whole text, not just the last part."
        self.arg_thinking_text = "Thinking..."
        self.arg_generating_text = "Generating..."
        self.arg_markdown_think_start = "Thinking..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**User:**"
        self.arg_role_assistant_text = "**Assistant:**"
        self.arg_like_prompt = "I liked your last response :)"
        self.arg_dislike_prompt = "I disliked your last response :("
        self.arg_input_placeholder = "Ask something to the AI"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Models"
        self.btn_new_tab = "New"
        self.btn_stop = "Stop"
        self.btn_clear = "Clear"
        self.btn_top = "Top"
        self.btn_save = "Save"
        self.btn_upload = "Upload"
        self.btn_close = "Close"
        self.btn_more = "More"
        self.btn_run_cmd = "Run a command"
        self.detail_user = "User"
        self.detail_ai = "AI"
        self.detail_temperature = "Temp"
        self.detail_history = "History"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Stream"
        self.detail_search = "Search"
        self.detail_image = "Image"
        self.detail_memory = "Memory"
        self.detail_document = "Document"
        self.detail_seed = "Seed"
