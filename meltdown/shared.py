class Shared:
    def __init__(self) -> None:
        self.meta_exclude = [
            "what",
            "where",
            "how",
            "who",
            "and",
            "the",
            "when",
            "that",
            "this",
            "does",
            "was",
        ]

        self.max_file_name_length = 50
        self.similar_threshold = 0.7
        self.trim_threshold = 15
        self.split_long_length = 35
        self.say_limit = 2000
        self.think_token_start = "<think>"
        self.think_token_end = "</think>"
        self.role_user_token = "<|user|>"
        self.role_assistant_token = "<|assistant|>"
        self.role_system_token = "</|system|>"
        self.spellcheck_min_length = 5
        self.meta_min_length = 3
        self.max_log = 50
        self.changes_delay = 250
        self.max_changes = 50
        self.max_file_list = 100
        self.save_delay = 500


shared = Shared()
