import os

translations = {
    "chinese.py": "纯文本",
    "danish.py": "Almindelig tekst",
    "dutch.py": "Platte tekst",
    "finnish.py": "Pelkkä teksti",
    "french.py": "Texte brut",
    "german.py": "Klartext",
    "hindi.py": "सादा पाठ",
    "icelandic.py": "Hreinn texti",
    "indonesian.py": "Teks Biasa",
    "italian.py": "Testo normale",
    "japanese.py": "プレーンテキスト",
    "korean.py": "일반 텍스트",
    "norwegian.py": "Ren tekst",
    "polish.py": "Zwykły tekst",
    "portuguese.py": "Texto simples",
    "quechua.py": "Yuraq qillqa",
    "russian.py": "Обычный текст",
    "spanish.py": "Texto sin formato",
    "swahili.py": "Maandishi Matupu",
    "swedish.py": "Ren text",
    "turkish.py": "Düz Metin",
    "vietnamese.py": "Văn bản thuần túy"
}

dir_path = "/mnt/struct_1/code/meltdown/meltdown/langs"

for filename, trans in translations.items():
    filepath = os.path.join(dir_path, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    for line in lines:
        new_lines.append(line)
        if line.startswith("        self.load_files = "):
            new_lines.append(f'        self.plain_text = "{trans}"\n')
            
    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

print("Done")
