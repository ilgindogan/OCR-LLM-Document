from fastapi import FastAPI, Request, UploadFile, File, Form, Body
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import fitz  # PyMuPDF
import difflib
from pathlib import Path
import requests
from glob import glob


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Extract images from PDF and save them to the specified folder
# This function extracts all images from a PDF file and saves them as .jpg files in the specified output folder.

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

# Extract text from PDF

def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    return [page.get_text() or "" for page in doc]

# Compare two texts and return the differences

def compare_texts(text1, text2):
    changed_pages = []
    diff_report = []

    for i, (t1, t2) in enumerate(zip(text1, text2)):
        if t1 != t2:
            changed_pages.append(f"page {i+1}")
            diff = list(difflib.unified_diff(t1.splitlines(), t2.splitlines(),
                                            fromfile=f"orj.pdf page {i+1}",
                                            tofile=f"edit3.pdf page {i+1}",
                                            lineterm=""))
            diff_report.append(f"--- Differences: page {i+1} ---\n" + "\n".join(diff) + "\n")
    return changed_pages, diff_report


# upload and compare endpoint
@app.post("/upload_and_diff")
async def upload_and_diff(
    orj_pdf: UploadFile = File(...),
    edit_pdf: UploadFile = File(...),
    out_folder: str = Form("pdf_diff_outputs")
):
    os.makedirs(out_folder, exist_ok=True)
    orj_path = os.path.join(out_folder, "orj_uploaded.pdf")
    edit_path = os.path.join(out_folder, "edit_uploaded.pdf")
    # Save the uploaded files

    with open(orj_path, "wb") as f:
        f.write(await orj_pdf.read())
    with open(edit_path, "wb") as f:
        f.write(await edit_pdf.read())
    # Extract images from PDFs and save them
    extract_images_from_pdf(orj_path, os.path.join(out_folder, 'orj_images'))
    extract_images_from_pdf(edit_path, os.path.join(out_folder, 'edit_images'))
    # Extract texts from PDFs
    text_orj = extract_text(orj_path)
    text_edit = extract_text(edit_path)
    # Find differences (page-based)
    changed_pages, diff_report = compare_texts(text_orj, text_edit)
    # Save diff to file
    diff_path = os.path.join(out_folder, "text_diff.txt")
    with open(diff_path, "w", encoding="utf-8") as f:
        f.write("\n".join(diff_report))
    changed_pages_path = os.path.join(out_folder, "changed_pages.txt")
    with open(changed_pages_path, "w", encoding="utf-8") as f:
        f.write("\n".join(changed_pages))
    # Return the result
    return JSONResponse({
        "images_orj": os.path.join(out_folder, 'orj_images'),
        "images_edit": os.path.join(out_folder, 'edit_images'),
        "text_diff": diff_report,
        "changed_pages": changed_pages,
        "diff_file": diff_path,
        "changed_pages_file": changed_pages_path
    })

@app.post("/get_all_image_diff")
async def get_all_image_diff(
):
    orj_folder = "pdf_diff_outputs/orj_images"
    edit_folder = "pdf_diff_outputs/edit_images"
    diff_api_url = "https://b1ed9d872d06.ngrok-free.app" 
    API_KEY = "supersecret"
    # Get all images from the specified folders and compare them using the provided API URL
    edit_images = sorted(glob(os.path.join(edit_folder, '*.*')))
    results = []

    for edit_img in edit_images:
        try:
            with open(edit_img, "rb") as f2:
                files = {
                    "file": (os.path.basename(edit_img), f2, "image/jpeg")
                }
                data = {"prompt": "Sadece görüntüdeki metni aynen çıkar. Ek açıklama yazma. yorum yapma.!", "max_new_tokens": "512"}
                response = requests.post(f"{diff_api_url}/ocr", files=files, data=data, headers={"X-API-Key": API_KEY}, timeout=120)
                diff_result = response.json()
        except Exception as e:
            diff_result = {"error": str(e)}
        results.append({
            "edit_image": edit_img,
            "diff_result": diff_result
        })
    return JSONResponse({"image_diffs": results})

if __name__ == "__main__":
    uvicorn.run("fastapi_service:app", host="127.0.0.1", port=8000, reload=True)
