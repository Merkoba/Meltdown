#!/usr/bin/env bash

root="$(dirname "$(readlink -f "$0")")"
cd "$root"

if [ -f /etc/NIXOS ]; then
    python -m meltdown.main "$@"
else
    venv/bin/python -m meltdown.main "$@"
fi