from resume_cli.mock import mock_extract_resume_info
from resume_cli.models import ResumeInfo


def test_mock_extract_resume_info_returns_valid_model() -> None:
    result = mock_extract_resume_info(
        "姓名：张三\n城市：北京\nalice@example.com 138-0000-0000 Python FastAPI"
    )

    assert isinstance(result, ResumeInfo)
    assert result.name == "张三"
    assert result.city == "北京"
    assert result.email == "alice@example.com"
    assert result.phone == "138-0000-0000"
    assert result.skills == ["Python", "FastAPI"]


def test_mock_extract_resume_info_extracts_education() -> None:
    result = mock_extract_resume_info(
        "教育经历\n北京大学 本科 计算机科学与技术 2024\n技能：Python React Docker"
    )

    assert result.education
    assert result.education[0].school == "北京大学"
    assert result.education[0].degree == "本科"
    assert "计算机" in result.education[0].major
