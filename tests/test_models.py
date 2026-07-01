import pytest
from pydantic import ValidationError

from resume_cli.models import ResumeInfo, ScoreDraft, build_score_result


def test_build_score_result_calculates_weighted_overall_score() -> None:
    result = build_score_result(
        ScoreDraft(
            skill_score=80,
            experience_score=70,
            education_score=60,
            comment="ok",
            interview_questions=["q1"],
        )
    )

    assert result.overall_score == 73
    assert result.interview_questions == ["q1"]


def test_score_draft_rejects_out_of_range_score() -> None:
    with pytest.raises(ValidationError):
        ScoreDraft(
            skill_score=101,
            experience_score=70,
            education_score=60,
            comment="bad",
            interview_questions=[],
        )


def test_resume_info_requires_schema_fields() -> None:
    with pytest.raises(ValidationError):
        ResumeInfo.model_validate({})


def test_score_draft_rejects_string_score() -> None:
    with pytest.raises(ValidationError):
        ScoreDraft(
            skill_score="88",
            experience_score=70,
            education_score=60,
            comment="bad",
            interview_questions=[],
        )
