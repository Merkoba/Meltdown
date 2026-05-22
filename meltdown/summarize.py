from __future__ import annotations

# Modules
from .args import args
from .display import display
from .model import model
from .utils import utils
from .formats import formats
from .output import Output


class Summarize:
    def summarize(self, tab_id: str | None = None) -> None:
        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        text = formats.get_text(tabconvo.convo, "minimal")

        if not text:
            text = display.get_text(tab_id)

            if not text:
                return

        prompt = {}

        sumprompt = args.summarize_prompt
        sumprompt = utils.replace_keywords(sumprompt)
        mrk = Output.marker_tab

        prompt["user"] = f"Please summarize {mrk}{tab_id}{mrk}"
        prompt["text"] = f"{sumprompt}: "
        prompt["text"] += text

        tab_id = display.make_tab()

        if not tab_id:
            return

        model.stream(prompt, tab_id=tab_id)


summarize = Summarize()
