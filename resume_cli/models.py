from typing import List

from pydantic import BaseModel, Field


class Education(BaseModel):
    school: str = ""
    major: str = ""
    degree: str = ""
    graduation_time: str = ""


class ResumeInfo(BaseModel):
    name: str
    phone: str
    email: str
    city: str
    education: List[Education]
    skills: List[str]


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class ScoreDraft(BaseModel):
    skill_score: int = Field(strict=True, ge=0, le=100)
    experience_score: int = Field(strict=True, ge=0, le=100)
    education_score: int = Field(strict=True, ge=0, le=100)
    comment: str
    interview_questions: List[str] = Field(default_factory=list)


class ScoreResult(BaseModel):
    overall_score: int = Field(strict=True, ge=0, le=100)
    skill_score: int = Field(strict=True, ge=0, le=100)
    experience_score: int = Field(strict=True, ge=0, le=100)
    education_score: int = Field(strict=True, ge=0, le=100)
    comment: str
    interview_questions: List[str] = Field(default_factory=list)


def build_score_result(draft: ScoreDraft) -> ScoreResult:
    overall_score = round(
        draft.skill_score * 0.45
        + draft.experience_score * 0.40
        + draft.education_score * 0.15
    )
    return ScoreResult(
        overall_score=overall_score,
        skill_score=draft.skill_score,
        experience_score=draft.experience_score,
        education_score=draft.education_score,
        comment=draft.comment,
        interview_questions=draft.interview_questions,
    )
