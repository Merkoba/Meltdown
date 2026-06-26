#!/usr/bin/env bash
cd meltdown
clear &&
ruff format && ruff check --fix &&
mypy --strict --strict --strict --fix main.py &&
pyright &&