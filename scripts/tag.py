#!/usr/bin/env python

import os
import sys
import git
import json
from pathlib import Path

here = Path(__file__).resolve()
parent = here.parent.parent
os.chdir(parent)

repo = git.Repo(".")

if repo.is_dirty(untracked_files=True):
    print(
        "Error: You have uncommitted changes in your working tree. Please commit or stash them before tagging."
    )

    sys.exit(1)

try:
    if repo.git.cherry():
        print(
            "Error: You have local commits that have not been pushed to the remote repository."
        )

        sys.exit(1)
except git.exc.GitCommandError:  # type: ignore
    print(
        "Warning: Could not verify unpushed commits (upstream tracking branch might not be set)."
    )

with open("meltdown/manifest.json") as f:
    manifest = json.loads(f.read())

version = manifest["version"]
repo.create_tag(version)
repo.remotes.origin.push(version)
print(f"Created tag: {version}")
