#!/usr/bin/env bash
source venv/bin/activate &&
cd meltdown
clear &&
ruff format && ruff check --fix &&
mypy --strict --strict --strict --fix main.py &&
pyright --fix &&
deactivate