from resume_cli.mock import mock_extract_resume_info, mock_score_resume_match
from resume_cli.models import ResumeInfo, ScoreResult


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
        "教育经历\n北京大学 本科 计算机科学与技术 2020.09 ~ 2024.06\n技能：Python React Docker"
    )

    assert result.education
    assert result.education[0].school == "北京大学"
    assert result.education[0].degree == "本科"
    assert "计算机" in result.education[0].major
    assert result.education[0].graduation_time == "2024.06"


def test_mock_score_resume_match_returns_valid_score_result() -> None:
    result = mock_score_resume_match(
        "本科 计算机 React Python Docker 项目经历 全栈 接口 部署",
        "要求 React Python Docker 全栈开发经验",
    )

    assert isinstance(result, ScoreResult)
    assert 0 <= result.overall_score <= 100
    assert result.skill_score > 50
    assert result.interview_questions
