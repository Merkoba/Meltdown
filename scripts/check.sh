#!/usr/bin/env bash
# Run the checks without formatting anything (see scripts/fix.sh for that).
cd "$(dirname "$0")/.." || exit
ruff check &&
mypy --strict -m meltdown &&
pyright &&
(cd tests && PYTHONPATH=.. python -m unittest < /dev/null)
