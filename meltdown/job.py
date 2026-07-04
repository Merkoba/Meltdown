from typing import Any
from .args import args
from .config import config

PromptArg = dict[str, Any]


class Job:
    def __init__(
        self,
        tab_id: str,
        prompt: PromptArg,
        model: str = "",
        multiple: bool = False,
    ) -> None:
        self.tab_id = tab_id
        self.prompt = prompt
        self.model = model
        self.is_image = False
        self.multiple = multiple
        self.background = prompt.get("background", False)
        self.system = prompt.get("system", "")
        self.parameters = prompt.get("parameters", "")
        self.custom_tools = prompt.get("custom_tools", [])
        self.custom_toolfuncs = prompt.get("custom_toolfuncs", {})
        self.scroll = prompt.get("scroll", True)
        self.autoscroll = prompt.get("autoscroll", False)
        self.show_prompt = prompt.get("show_prompt", True)
        self.no_history = prompt.get("no_history", False)
        self.files = prompt.get("files", [])
        self.prompt_text = prompt.get("text", "").strip()
        self.prompt_user = prompt.get("user", "").strip()
        self.history_cutoff = prompt.get("history_cutoff", -1)
        self.prepend = prompt.get("prepend", None)
        self.append = prompt.get("append", None)
        self.title = prompt.get("title", "")
        self.name_ai = prompt.get("name_ai", config.name_ai)
        self.avatar_ai = prompt.get("avatar_ai", config.avatar_ai)
        self.characters = prompt.get("characters", config.characters)

        if args.model_fallbacks and (not multiple):
            self.fallbacks = True
        else:
            self.fallbacks = False
