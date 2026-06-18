import os
import re

translations = {
    "chinese.py": ("修复", "修复语法和拼写"),
    "danish.py": ("Ret", "Ret grammatik og stavemåde"),
    "dutch.py": ("Verbeter", "Verbeter grammatica en spelling"),
    "finnish.py": ("Korjaa", "Korjaa kielioppi ja oikeinkirjoitus"),
    "french.py": ("Corriger", "Corriger la grammaire et l'orthographe"),
    "german.py": ("Korrigieren", "Grammatik und Rechtschreibung korrigieren"),
    "hindi.py": ("ठीक करें", "व्याकरण और वर्तनी ठीक करें"),
    "icelandic.py": ("Laga", "Laga málfræði og stafsetningu"),
    "indonesian.py": ("Perbaiki", "Perbaiki tata bahasa dan ejaan"),
    "italian.py": ("Correggi", "Correggi grammatica e ortografia"),
    "japanese.py": ("修正", "文法とスペルを修正"),
    "korean.py": ("수정", "문법 및 맞춤법 수정"),
    "norwegian.py": ("Fiks", "Fiks grammatikk og staving"),
    "polish.py": ("Popraw", "Popraw gramatykę i pisownię"),
    "portuguese.py": ("Corrigir", "Corrigir gramática e ortografia"),
    "quechua.py": ("Allichay", "Qillqayta allichay"),
    "russian.py": ("Исправить", "Исправить грамматику и орфографию"),
    "spanish.py": ("Corregir", "Corregir gramática y ortografía"),
    "swahili.py": ("Rekebisha", "Rekebisha sarufi na tahajia"),
    "swedish.py": ("Fixa", "Fixa grammatik och stavning"),
    "turkish.py": ("Düzelt", "Dilbilgisi ve yazımı düzelt"),
    "vietnamese.py": ("Sửa", "Sửa ngữ pháp và chính tả"),
}

langs_dir = "/mnt/struct_1/code/meltdown/meltdown/langs"

for lang_file, (verb, tip) in translations.items():
    file_path = os.path.join(langs_dir, lang_file)
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # If tip_fix is already there, maybe it got partially applied? 
        # Clean up if needed, but since it didn't match verb_fix, tip_fix wasn't inserted.
        if "self.verb_fix =" not in content:
            content = re.sub(
                r'(self\.noun_prompt\s*=\s*".*?")',
                rf'\1\n        self.verb_fix = "{verb}"\n        self.tip_fix = "{tip}"',
                content,
                count=1
            )
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Updated {lang_file}")
