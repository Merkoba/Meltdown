import os

translations = {
    "chinese.py": '        self.image_created = "图像已创建"\n',
    "french.py": '        self.image_created = "Image créée"\n',
    "german.py": '        self.image_created = "Bild erstellt"\n',
    "hindi.py": '        self.image_created = "छवि बनाई गई"\n',
    "indonesian.py": '        self.image_created = "Gambar dibuat"\n',
    "italian.py": '        self.image_created = "Immagine creata"\n',
    "japanese.py": '        self.image_created = "画像が作成されました"\n',
    "korean.py": '        self.image_created = "이미지 생성됨"\n',
    "polish.py": '        self.image_created = "Obraz utworzony"\n',
    "portuguese.py": '        self.image_created = "Imagem criada"\n',
    "russian.py": '        self.image_created = "Изображение создано"\n',
    "spanish.py": '        self.image_created = "Imagen creada"\n',
    "turkish.py": '        self.image_created = "Görüntü oluşturuldu"\n',
    "vietnamese.py": '        self.image_created = "Đã tạo hình ảnh"\n'
}

for lang_file, translation in translations.items():
    filepath = os.path.join("meltdown/langs", lang_file)
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            lines = f.readlines()
        
        new_lines = []
        for line in lines:
            new_lines.append(line)
            if "self.detail_image =" in line:
                new_lines.append(translation)
        
        with open(filepath, "w") as f:
            f.writelines(new_lines)
        print(f"Updated {lang_file}")
