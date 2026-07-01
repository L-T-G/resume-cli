from pathlib import Path

from resume_cli.errors import ResumeCliError


def read_jd_text(jd_path: Path) -> str:
    if not jd_path.exists():
        raise ResumeCliError(f"JD file not found: {jd_path}")

    if not jd_path.is_file():
        raise ResumeCliError(f"JD path is not a file: {jd_path}")

    try:
        text = jd_path.read_text(encoding="utf-8").strip()
    except UnicodeDecodeError as exc:
        raise ResumeCliError(f"Failed to read JD file as UTF-8: {exc}") from exc
    except OSError as exc:
        raise ResumeCliError(f"Failed to read JD file: {exc}") from exc

    if not text:
        raise ResumeCliError(f"JD file is empty: {jd_path}")

    return text
