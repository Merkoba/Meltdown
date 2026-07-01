#!/usr/bin/env bash
cd "$(dirname "$0")/.." || exit
clear &&
ruff format && ruff check --fix &&
mypy --strict -m meltdown &&
pyright