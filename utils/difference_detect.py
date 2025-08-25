import fitz  # PyMuPDF
import difflib
import json
from pathlib import Path

# Set your folder path
ORJ = "./pdf_folder/orj.pdf"
EDIT = "./pdf_folder/edit2.pdf"
OUT = Path("pdf_diff_outputs")
OUT.mkdir(exist_ok=True)

# PDf to text extract
def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    return [page.get_text() or "" for page in doc]



# --- Sayfa bazlı farkları bul ---
def compare_pages(text_orj, text_edit):
    changed_pages = []
    diff_report = []
    for i, (t1, t2) in enumerate(zip(text_orj, text_edit)):
        if t1 != t2:
            changed_pages.append(f"page {i+1}")
            diff = list(difflib.unified_diff(t1.splitlines(), t2.splitlines(),
                                            fromfile=f"orj.pdf page {i+1}",
                                            tofile=f"edit3.pdf page {i+1}",
                                            lineterm=""))
            diff_report.append(f"--- Farklılık: page {i+1} ---\n" + "\n".join(diff) + "\n")
    return changed_pages, diff_report



# --- Çalıştır ---
text_orj = extract_text(ORJ)
text_edit = extract_text(EDIT)

# Sayfa bazlı fark
changed_pages, diff_report = compare_pages(text_orj, text_edit)

# Kaydet
(Path(OUT/"text_diff.txt")).write_text("\n".join(diff_report), encoding="utf-8")
(Path(OUT/"changed_pages.txt")).write_text("\n".join(changed_pages), encoding="utf-8")

print("Farklılık olan sayfalar:", changed_pages)
print("Metin farkları ->", OUT/"text_diff.txt")
print("Farklı sayfa listesi ->", OUT/"changed_pages.txt")
print("Form farkları ->", OUT/"forms_diff.json")
