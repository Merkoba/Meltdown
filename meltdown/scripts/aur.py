import urllib.request
import urllib.error
from typing import Any


def main(api: Any) -> None:
    target = api.get_input("Check AUR Package")

    if not target:
        return

    api.print(f"Checking the `{target}` package.")
    url = f"https://aur.archlinux.org/cgit/aur.git/plain/PKGBUILD?h={target}"

    try:
        req = urllib.request.Request(url)

        with urllib.request.urlopen(req) as response:
            pkgbuild_content = response.read().decode("utf-8")

    except urllib.error.URLError as e:
        api.print(f"Failed to fetch PKGBUILD: {e}")
        return

    path = api.stash(pkgbuild_content)
    api.command("new", f"AUR: {target}")
    prompt = "Review this PKGBUILD for any security issues, unusual commands, or suspicious network calls."
    api.prompt(prompt, files=[path])
