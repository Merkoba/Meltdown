#!/usr/bin/env bash
# Run the live GUI tests on a private virtual display with a throwaway profile.
# Usage: tests/gui/run.sh [scenario ...]   (default: all of them)
# Needs Xvfb. Nothing here touches your real display, config or data.

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"

if ! command -v Xvfb > /dev/null; then
    echo "Xvfb is required to run the GUI tests."
    exit 1
fi

if [ $# -eq 0 ]; then
    set -- smoke startup fuzz events
fi

# Find a display number nobody is using
NUM=97

while [ -e "/tmp/.X11-unix/X$NUM" ]; do
    NUM=$((NUM + 1))
done

Xvfb ":$NUM" -screen 0 1280x900x24 > /dev/null 2>&1 &
XVFB_PID=$!
WORK="$(mktemp -d)"

cleanup() {
    kill "$XVFB_PID" 2> /dev/null
    rm -rf "$WORK"
}

trap cleanup EXIT
sleep 2
FAILED=0

for NAME in "$@"; do
    echo "=== $NAME ==="
    mkdir -p "$WORK/$NAME"

    # Stdin must be closed: the app reads all of it at startup when it isn't a terminal
    DISPLAY=":$NUM" WAYLAND_DISPLAY="" XDG_SESSION_TYPE=x11 PYTHONPATH="$ROOT" \
        timeout 900 python3 "$DIR/$NAME.py" "$WORK/$NAME" < /dev/null

    CODE=$?

    if [ $CODE -ne 0 ]; then
        echo "$NAME failed (exit code $CODE)"
        FAILED=1
    fi
done

exit $FAILED
