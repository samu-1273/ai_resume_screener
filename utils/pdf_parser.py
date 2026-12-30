from io import BytesIO
from pypdf import PdfReader


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract and normalize text from an uploaded PDF file."""
    pdf_bytes = BytesIO(uploaded_file.getvalue())
    reader = PdfReader(pdf_bytes)

    pages_text = []
    for page in reader.pages:
        text = page.extract_text() or ""
        cleaned = " ".join(text.split())
        if cleaned:
            pages_text.append(cleaned)

    return "\n\n".join(pages_text).strip()