import pdfplumber
import docx

def extract_text(file_storage):
    filename = file_storage.filename.lower()
    text = ""

    if filename.endswith(".pdf"):
        try:
            with pdfplumber.open(file_storage) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception:
            text = ""
    elif filename.endswith(".docx"):
        try:
            doc = docx.Document(file_storage)
            text = "\n".join(p.text for p in doc.paragraphs)
        except Exception:
            text = ""
    else:
        try:
            text = file_storage.read().decode("utf-8", errors="ignore")
        except Exception:
            text = ""

    return file_storage.filename, text
