from pathlib import Path

import pytest

from resume_cli.errors import PdfReadError
from resume_cli.pdf import validate_pdf_path


def test_validate_pdf_path_rejects_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.pdf"

    with pytest.raises(PdfReadError, match="File not found"):
        validate_pdf_path(missing)


def test_validate_pdf_path_rejects_non_pdf_file(tmp_path: Path) -> None:
    text_file = tmp_path / "resume.txt"
    text_file.write_text("not a pdf", encoding="utf-8")

    with pytest.raises(PdfReadError, match="Not a PDF file"):
        validate_pdf_path(text_file)
