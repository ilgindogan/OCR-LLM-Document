import os

import fitz  # PyMuPDF

def extract_images_from_pdf(pdf_path, output_folder):
    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)
    img_count = 0

    for page_index in range(len(doc)):
        page = doc[page_index]
        images = page.get_images(full=True)
        for img_index, img in enumerate(images):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            # Save all images as .jpg
            img_count += 1
            img_filename = f"image_{page_index+1}_{img_index+1}.jpg"
            img_path = os.path.join(output_folder, img_filename)
            with open(img_path, "wb") as img_file:
                img_file.write(image_bytes)
    print(f"{img_count} görsel çıkarıldı.")

# Kullanım örneği:
extract_images_from_pdf("edit3.pdf", "ciktilar")