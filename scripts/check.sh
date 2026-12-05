#!/usr/bin/env bash
cd server &&
ruff check &&
mypy --strict app.py &&
pyright