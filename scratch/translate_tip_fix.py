import os
import re

translations = {
    "chinese.py": "修复语法和拼写",
    "danish.py": "Ret grammatik og stavemåde",
    "dutch.py": "Verbeter grammatica en spelling",
    "finnish.py": "Korjaa kielioppi ja oikeinkirjoitus",
    "french.py": "Corriger la grammaire et l'orthographe",
    "german.py": "Grammatik und Rechtschreibung korrigieren",
    "hindi.py": "व्याकरण और वर्तनी ठीक करें",
    "icelandic.py": "Laga málfræði og stafsetningu",
    "indonesian.py": "Perbaiki tata bahasa dan ejaan",
    "italian.py": "Correggi grammatica e ortografia",
    "japanese.py": "文法とスペルを修正",
    "korean.py": "문법 및 맞춤법 수정",
    "norwegian.py": "Fiks grammatikk og staving",
    "polish.py": "Popraw gramatykę i pisownię",
    "portuguese.py": "Corrigir gramática e ortografia",
    "quechua.py": "Qillqayta allichay",
    "russian.py": "Исправить грамматику и орфографию",
    "spanish.py": "Corregir gramática y ortografía",
    "swahili.py": "Rekebisha sarufi na tahajia",
    "swedish.py": "Fixa grammatik och stavning",
    "turkish.py": "Dilbilgisi ve yazımı düzelt",
    "vietnamese.py": "Sửa ngữ pháp và chính tả",
}

langs_dir = "/mnt/struct_1/code/meltdown/meltdown/langs"

for lang_file, translation in translations.items():
    file_path = os.path.join(langs_dir, lang_file)
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        if "self.tip_fix =" not in content:
            # find self.verb_fix = "..." and insert self.tip_fix after it
            content = re.sub(
                r'(self\.verb_fix\s*=\s*".*?")',
                rf'\1\n        self.tip_fix = "{translation}"',
                content,
                count=1
            )
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        print(f"Updated {lang_file}")
