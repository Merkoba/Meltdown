from __future__ import annotations

# Standard
import threading
from typing import Any
from collections.abc import Callable

# Libraries
import requests  # type: ignore

# Modules
from .app import app
from .args import args
from .utils import utils

Action = Callable[[str, str, str], None]


class Melt:
    def __init__(
        self,
        text: str,
        title: str,
        tab_id: str,
        after_upload: Action,
        timeout: int = 60,
        on_fail: Any = None,
    ) -> None:
        self.text = text
        self.title = title
        self.tab_id = tab_id
        self.after_upload = after_upload
        self.timeout = timeout
        self.on_fail = on_fail

        self.headers = {
            "User-Agent": "Meltdown Upload Service",
            "Content-Type": "application/json",
        }

        thread = threading.Thread(target=self.post)
        thread.daemon = True
        thread.start()

    def post(self) -> None:
        try:
            res = requests.post(
                f"{args.melt_site}/upload",
                headers=self.headers,
                timeout=self.timeout,
                json={
                    "title": self.title,
                    "content": self.text if len(self.text) > 0 else ".",
                },
            )

            if res.status_code != 200:
                utils.error(f"Melt returned status code {res.status_code}: {res.text}")

                self.fail()
                return

            data = res.json()
            doc_id = data.get("id")
            url = f"{args.melt_site}/{doc_id}" if doc_id else data.get("url")
            password = data.get("password")

            if url and password:
                # Callbacks touch the UI, so run them on the Tk main loop
                app.root.after(0, lambda: self.after_upload(url, password, self.tab_id))
            else:
                utils.error("Melt API returned invalid data")
                self.fail()
        except Exception as e:
            utils.error(f"Upload to Melt failed: {e}")
            self.fail()

    def fail(self) -> None:
        """Run the failure callback on the Tk main loop."""
        if self.on_fail:
            app.root.after(0, self.on_fail)
