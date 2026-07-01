from typing import List

from pydantic import BaseModel, Field


class Education(BaseModel):
    school: str = ""
    major: str = ""
    degree: str = ""
    graduation_time: str = ""


class ResumeInfo(BaseModel):
    name: str = ""
    phone: str = ""
    email: str = ""
    city: str = ""
    education: List[Education] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens
