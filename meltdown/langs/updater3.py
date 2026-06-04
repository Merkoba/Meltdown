import os
import re

replacements = {
    "english.py": r'self\.color_light = "White"',
    "spanish.py": r'self\.color_light = "Blanco"',
    "french.py": r'self\.color_light = "Blanc"',
    "german.py": r'self\.color_light = "Weiß"',
    "italian.py": r'self\.color_light = "Bianco"',
    "portuguese.py": r'self\.color_light = "Branco"',
    "russian.py": r'self\.color_light = "Белый"',
    "chinese.py": r'self\.color_light = "白色"',
    "japanese.py": r'self\.color_light = "ホワイト"',
    "korean.py": r'self\.color_light = "흰색"',
    "polish.py": r'self\.color_light = "Biały"',
    "turkish.py": r'self\.color_light = "Beyaz"',
    "hindi.py": r'self\.color_light = "सफेद"',
    "indonesian.py": r'self\.color_light = "Putih"',
    "vietnamese.py": r'self\.color_light = "Trắng"'
}

new_values = {
    "english.py": "Light",
    "spanish.py": "Claro",
    "french.py": "Clair",
    "german.py": "Hell",
    "italian.py": "Chiaro",
    "portuguese.py": "Claro",
    "russian.py": "Светлый",
    "chinese.py": "浅色",
    "japanese.py": "ライト",
    "korean.py": "라이트",
    "polish.py": "Jasny",
    "turkish.py": "Açık",
    "hindi.py": "लाइट",
    "indonesian.py": "Terang",
    "vietnamese.py": "Sáng"
}

target_dir = "/mnt/struct_1/code/meltdown/meltdown/langs/"

for filename, old_pattern in replacements.items():
    filepath = os.path.join(target_dir, filename)
    if not os.path.exists(filepath):
        print(f"File {filepath} not found.")
        continue

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    new_line = f'self.color_light = "{new_values[filename]}"'
    content = re.sub(old_pattern, new_line, content)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

print("Done")
