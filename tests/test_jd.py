from pathlib import Path

import pytest

from resume_cli.errors import ResumeCliError
from resume_cli.jd import read_jd_text


def test_read_jd_text_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ResumeCliError, match="JD file not found"):
        read_jd_text(tmp_path / "missing.txt")


def test_read_jd_text_rejects_empty_file(tmp_path: Path) -> None:
    jd_path = tmp_path / "jd.txt"
    jd_path.write_text("   ", encoding="utf-8")

    with pytest.raises(ResumeCliError, match="JD file is empty"):
        read_jd_text(jd_path)
