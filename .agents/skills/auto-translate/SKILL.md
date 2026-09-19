---
name: auto-translate
description: Use this skill whenever the user asks to translate new items from the english.py file to other language files, or mentions i18n localization updates.
---
# Auto-Translation Workflow

1) Use git diff on the last commit to identify which items were added to the english.py file.

2) Translate the items to all the other languages and add them to their respective files, respecting the orders. Following the conventions used in the file and similar items for consistency.

3) Run ./scripts/check_langs.sh to ensure all languages have the same keys.