from __future__ import annotations

# Standard
from typing import Any

# Modules
from .args import args
from .display import display
from .models import models
from .utils import utils


class Summarize:
    def summarize(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        prompt: dict[str, Any] = {}
        sumprompt = args.summarize_prompt
        sumprompt = utils.replace_keywords(sumprompt)
        prompt["user"] = "Please summarize:"
        prompt["text"] = sumprompt
        prompt["files"] = [f"Tab: {tabconvo.tab.conversation_id}"]

        if args.summarize_model:
            prompt["model"] = args.summarize_model

        tab_id = display.make_tab(f"Summary for {tabconvo.convo.name}")

        if not tab_id:
            return

        models.stream(prompt, tab_id=tab_id)


summarize = Summarize()
