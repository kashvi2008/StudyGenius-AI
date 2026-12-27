import os
import pdfplumber
from docx import Document
from pptx import Presentation

def extract_pdf(file_path):
    text = []

    print("PDF EXTRACTION STARTED", flush=True)

    with pdfplumber.open(file_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"TOTAL PDF PAGES: {total_pages}", flush=True)

        for index, page in enumerate(pdf.pages, start=1):
            print(f"EXTRACTING PAGE {index}/{total_pages}", flush=True)

            page_text = page.extract_text()

            if page_text:
                text.append(page_text)

    extracted_text = "\n".join(text)

    print("PDF EXTRACTION FINISHED", flush=True)
    print("TOTAL CHARACTERS:", len(extracted_text), flush=True)

    return extracted_text

def extract_docx(file_path):
    document = Document(file_path)
    text = []
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)
    return "\n".join(text)
def extract_pptx(file_path):
    presentation = Presentation(file_path)
    text = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                if shape.text.strip():
                    text.append(shape.text)
    return "\n".join(text)
def extract_txt(file_path):
    with open(
        file_path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as file:
        return file.read()
def extract_text(file_path):
    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".pdf":
        return extract_pdf(file_path)
    elif extension == ".docx":
        return extract_docx(file_path)
    elif extension == ".pptx":
        return extract_pptx(file_path)
    elif extension == ".txt":
        return extract_txt(file_path)
    else:
        raise ValueError(
            "Unsupported file format."
        )