from __future__ import annotations

# Standard
from typing import Any

# Modules
from .args import args
from .config import config
from .characters import characters
from .fragments import fragments
from .system_prompt import system_prompt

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
        self.generator = prompt.get("generator") or False
        self.background = prompt.get("background") or False
        self.system = system_prompt.get_system(prompt.get("system"))
        self.parameters = prompt.get("parameters") or config.parameters
        self.custom_tools = prompt.get("custom_tools") or []
        self.custom_toolfuncs = prompt.get("custom_toolfuncs") or {}
        self.scroll = prompt.get("scroll", args.auto_scroll)
        self.scroll_anchor = prompt.get("scroll_anchor", args.auto_scroll_anchor)
        self.autoscroll = prompt.get("autoscroll") or False
        self.show_prompt = prompt.get("show_prompt", True)
        self.skip_history = prompt.get("skip_history") or False
        self.no_history = prompt.get("no_history") or False
        self.files = prompt.get("files") or []
        prompt_text = prompt.get("text") or ""
        self.prompt_text = fragments.replace(prompt_text)
        prompt_user = prompt.get("user") or ""

        if (not prompt_user) and (not args.expand_prompt_fragments):
            prompt_user = prompt_text

        self.prompt_user = prompt_user
        self.history_cutoff = prompt.get("history_cutoff", -1)
        history_items = prompt.get("history_items") or []

        if isinstance(history_items, dict):
            history_items = [history_items]

        self.history_items = history_items
        self.prepend = prompt.get("prepend") or None
        self.append = prompt.get("append") or None
        self.title = prompt.get("title") or ""
        self.name_ai = prompt.get("name_ai") or config.name_ai
        self.characters = prompt.get("characters") or config.characters
        avatar = characters.get_avatar(self.name_ai, self.characters)
        self.avatar_ai = prompt.get("avatar_ai") or avatar or config.avatar_ai
        portrait = characters.get_portrait(self.name_ai, self.characters)
        self.portrait = prompt.get("portrait") or portrait or ""
        history = prompt.get("history")

        if history == None:
            self.history = config.history
        else:
            self.history = history

        max_tokens = prompt.get("max_tokens")

        if max_tokens == None:
            self.max_tokens = config.max_tokens
        else:
            self.max_tokens = max_tokens

        temperature = prompt.get("temperature")

        if temperature == None:
            self.temperature = config.temperature
        else:
            self.temperature = temperature

        seed = prompt.get("seed")

        if seed == None:
            self.seed = config.seed
        else:
            self.seed = seed

        self.fallback_models = prompt.get("fallback_models") or []

        if args.model_fallbacks and (not multiple):
            self.fallbacks = True
        else:
            self.fallbacks = False
