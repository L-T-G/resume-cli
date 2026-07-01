class ResumeCliError(Exception):
    """Base exception for user-facing resume-cli errors."""


class PdfReadError(ResumeCliError):
    """Raised when a PDF cannot be read or contains no extractable text."""
