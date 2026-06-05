#!/usr/bin/env bash

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LANGS_DIR="$DIR/../meltdown/langs"
ENG_FILE="$LANGS_DIR/english.py"

if [ ! -f "$ENG_FILE" ]; then
    echo "english.py not found!"
    exit 1
fi

# Extract property names from english.py
grep -oP '^\s*self\.\K[a-zA-Z0-9_]+' "$ENG_FILE" | sort > /tmp/eng_props.txt

ERRORS=0

for FILE in "$LANGS_DIR"/*.py; do
    FILENAME=$(basename "$FILE")
    if [ "$FILENAME" = "english.py" ] || [ "$FILENAME" = "language.py" ] || [ "$FILENAME" = "__init__.py" ]; then
        continue
    fi
    
    grep -oP '^\s*self\.\K[a-zA-Z0-9_]+' "$FILE" | sort > /tmp/loc_props.txt
    
    DIFF=$(diff -u /tmp/eng_props.txt /tmp/loc_props.txt)
    if [ -n "$DIFF" ]; then
        echo "Mismatch in $FILENAME:"
        echo "$DIFF"
        ERRORS=1
    fi
done

rm -f /tmp/eng_props.txt /tmp/loc_props.txt

if [ $ERRORS -eq 0 ]; then
    echo "All language files match english.py properties exactly."
    exit 0
else
    exit 1
fi
