from io import BytesIO
from pypdf import PdfReader

def extract_text(file_bytes: bytes) -> str:
    """
    Extract text from a PDF.
    Returns the combined text from all pages.
    """
    pdf_file = BytesIO(file_bytes)

    reader = PdfReader(pdf_file)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages).strip()