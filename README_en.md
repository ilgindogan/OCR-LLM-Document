# PDF Difference Detection Service

This project is a FastAPI service that detects text and image differences between two PDF files and provides the results via API.

## Features
- Extracts images from PDF files and saves them to folders.
- Compares text in PDF files page by page.
- Adds pages with differences and text differences to files and API responses.
- Provides endpoints to compare images using an external API.

## Usage

### 1. Start the Service
First, install the required packages:
```sh
pip install fastapi uvicorn pymupdf requests
```
Start the service:
```sh
python fastapi_service.py
```
or
```sh
uvicorn fastapi_service:app --reload
```

### 2. PDF Comparison
Upload two PDF files to the `/upload_and_diff` endpoint:
- `orj_pdf`: Original PDF
- `edit_pdf`: Edited PDF
- `out_folder`: (optional) output folder

Response includes:
- Image folder paths
- Page-based text differences
- List of pages with differences
- Paths to difference files

### 3. Image Comparison
Use the `/get_all_image_diff` endpoint to compare all images in two folders using an external API:
- `orj_folder`: Folder with original images
- `edit_folder`: Folder with edited images
- `diff_api_url`: API URL for image comparison

### 4. Difference Format
- Text differences are returned in diff format, page by page.
- How to read the diff output:
    - `--- Differences: page N ---`: There is a difference on page N.
    - `--- orj.pdf page N`: Page N of the original PDF.
    - `+++ edit.pdf page N`: Page N of the edited PDF.
    - `@@ -X,Y +A,B @@`: The range of lines where the difference occurs.
    - In the lines below:
        - Lines starting with a space: Common lines in both files.
        - Lines starting with `+`: Added only in the new PDF (edit.pdf).
        - Lines starting with `-`: Removed only from the old PDF (orj.pdf).
- Example:
    ```
    --- Differences: page 1 ---
    --- orj.pdf page 1
    +++ edit.pdf page 1
    @@ -94,3 +94,6 @@
     2887,50 TRY
     1443,50 TRY
     Yıllık
    +ılgın doğan
    +1234567
    +05420202691
    ```
    In this example, three lines were added to page 1 in the new PDF.

### 5. File Structure
- `pdf_diff_outputs/orj_images/`: Images extracted from the original PDF
- `pdf_diff_outputs/edit_images/`: Images extracted from the edited PDF
- `pdf_diff_outputs/text_diff.txt`: Page-based text differences
- `pdf_diff_outputs/changed_pages.txt`: List of pages with differences

## Example API Response
```json
{
  "images_orj": "pdf_diff_outputs/orj_images",
  "images_edit": "pdf_diff_outputs/edit_images",
  "text_diff": ["--- Differences: page 1 ---\n..."],
  "changed_pages": ["page 1", "page 3"],
  "diff_file": "pdf_diff_outputs/text_diff.txt",
  "changed_pages_file": "pdf_diff_outputs/changed_pages.txt"
}
```

## Notes
- Text in PDF files is compared page by page.
- Image comparison requires integration with an external API.
- All file paths and results are stored in the output folder.

## License
MIT
