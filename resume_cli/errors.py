class ResumeCliError(Exception):
    """Base exception for user-facing resume-cli errors."""


class PdfReadError(ResumeCliError):
    """Raised when a PDF cannot be read or contains no extractable text."""


class ConfigError(ResumeCliError):
    """Raised when required runtime configuration is missing."""


class AiError(ResumeCliError):
    """Raised when the AI provider call fails."""


class JsonResponseError(ResumeCliError):
    """Raised when an AI response cannot be parsed or validated as JSON."""
