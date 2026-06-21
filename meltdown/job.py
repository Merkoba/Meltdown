from typing import Any
from .args import args

PromptArg = dict[str, Any]


class Job:
    def __init__(
        self,
        tab_id: str,
        prompt: PromptArg,
        model: str = "",
        multiple: bool = False,
        background: bool = False,
        system: str = "",
    ) -> None:
        self.tab_id = tab_id
        self.prompt = prompt
        self.model = model
        self.is_image = False
        self.multiple = multiple
        self.background = background
        self.system = system

        if args.model_fallbacks and (not multiple):
            self.fallbacks = True
        else:
            self.fallbacks = False
