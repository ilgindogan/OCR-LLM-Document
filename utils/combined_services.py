import os
import fitz  # PyMuPDF
import difflib
from pathlib import Path

def extract_images_from_pdf(pdf_path, output_folder):
    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)
    for page_index in range(len(doc)):
        page = doc[page_index]
        images = page.get_images(full=True)
        for img_index, img in enumerate(images):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            img_filename = f"image_{page_index+1}_{img_index+1}.jpg"
            img_path = os.path.join(output_folder, img_filename)
            with open(img_path, "wb") as img_file:
                img_file.write(image_bytes)

def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    return [page.get_text() or "" for page in doc]

def compare_texts(text1, text2, out_path):
    diff_lines = list(difflib.unified_diff(
        text1.splitlines(), text2.splitlines(),
        fromfile="orj.pdf", tofile="edit.pdf", lineterm=""
    ))
    Path(out_path).write_text("\n".join(diff_lines), encoding="utf-8")

# PDF yolları
ORJ = "orj.pdf"
EDIT = "edit2.pdf"
OUT = Path("pdf_diff_outputs")
OUT.mkdir(exist_ok=True)

# 1. Görselleri ayır ve kaydet
extract_images_from_pdf(ORJ, OUT/"orj_images")
extract_images_from_pdf(EDIT, OUT/"edit_images")

# 2. Metinleri çıkar ve farklarını kaydet
text_orj = "\n".join(extract_text(ORJ))
text_edit = "\n".join(extract_text(EDIT))
compare_texts(text_orj, text_edit, OUT/"text_diff.txt")

print("Görseller kaydedildi ->", OUT/"orj_images", OUT/"edit_images")
print("Metin farkları ->", OUT/"text_diff.txt")