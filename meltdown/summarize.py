from __future__ import annotations

# Modules
from .args import args
from .display import display
from .models import models
from .utils import utils
from .formats import formats


class Summarize:
    def summarize(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        prompt = {}
        tl = args.tablink
        sumprompt = args.summarize_prompt
        sumprompt = utils.replace_keywords(sumprompt)
        prompt["user"] = f"Please summarize {tl}{tabconvo.tab.conversation_id}{tl}"
        prompt["text"] = sumprompt
        prompt["files"] = [f"Tab: {tabconvo.tab.conversation_id}"]

        if args.summarize_model:
            prompt["model"] = args.summarize_model

        tab_id = display.make_tab(f"Summary for {tab_id}")

        if not tab_id:
            return

        models.stream(prompt, tab_id=tab_id)


summarize = Summarize()
