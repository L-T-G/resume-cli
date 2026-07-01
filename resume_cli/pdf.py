from pathlib import Path
from typing import List

from pypdf import PdfReader

from resume_cli.errors import PdfReadError


def validate_pdf_path(pdf_path: Path) -> Path:
    """Validate that the input path points to a local PDF file."""
    if not pdf_path.exists():
        raise PdfReadError(f"File not found: {pdf_path}")

    if not pdf_path.is_file():
        raise PdfReadError(f"Path is not a file: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise PdfReadError(f"Not a PDF file: {pdf_path}")

    return pdf_path


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from all pages of a text-based PDF."""
    validate_pdf_path(pdf_path)

    try:
        reader = PdfReader(str(pdf_path))
        page_texts: List[str] = []

        for page in reader.pages:
            text = page.extract_text() or ""
            if text.strip():
                page_texts.append(text.strip())
    except Exception as exc:
        raise PdfReadError(f"Failed to read PDF: {exc}") from exc

    text = "\n\n".join(page_texts).strip()
    if not text:
        raise PdfReadError(
            "No text found in PDF. It may be a scanned PDF without OCR text."
        )

    return text
