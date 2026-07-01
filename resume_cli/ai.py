from dataclasses import dataclass
from typing import Generic, List, Optional, Type, TypeVar

import httpx
from anthropic import Anthropic
from pydantic import BaseModel, ValidationError

from resume_cli.config import get_settings
from resume_cli.errors import AiError, ConfigError, JsonResponseError
from resume_cli.json_utils import extract_json_object
from resume_cli.models import ScoreDraft, ResumeInfo, TokenUsage


T = TypeVar("T", bound=BaseModel)


@dataclass(frozen=True)
class AiResult(Generic[T]):
    data: T
    usage: Optional[TokenUsage] = None


EXTRACT_SYSTEM_PROMPT = """You are a recruiting resume parsing assistant.
Extract structured candidate information from the resume text.

Rules:
- Return valid JSON only.
- Do not include Markdown code fences.
- Do not include explanations.
- If a field is missing, use an empty string or an empty array.
- Base the result only on the provided resume text.
"""


EXTRACT_USER_PROMPT = """Extract the following JSON object from the resume text:

{
  "name": "candidate name",
  "phone": "phone number",
  "email": "email address",
  "city": "current city",
  "education": [
    {
      "school": "school name",
      "major": "major",
      "degree": "degree",
      "graduation_time": "graduation time"
    }
  ],
  "skills": ["skill"]
}

Resume text:
__RESUME_TEXT__
"""


SCORE_SYSTEM_PROMPT = """You are a recruiting match evaluation assistant.
Evaluate a candidate resume against a job description.

Scoring dimensions:
- skill_score: technical skill match, weight 45%.
- experience_score: project and work experience match, weight 40%.
- education_score: education and academic background match, weight 15%.

Scoring scale:
- 90-100: excellent match.
- 80-89: strong match.
- 70-79: moderate match.
- 60-69: weak match.
- 0-59: poor match.

Rules:
- Return valid JSON only.
- Do not include Markdown code fences.
- Do not include explanations outside the JSON.
- Base the judgment only on evidence in the resume and JD.
- Do not assume missing skills or experience.
- Missing must-have requirements should significantly reduce the relevant score.
- Bonus skills may only slightly increase the score.
- Generate 2-5 interview questions targeting key gaps, uncertain evidence, or important JD requirements.
"""


SCORE_USER_PROMPT = """Return this JSON object:

{
  "skill_score": 88,
  "experience_score": 80,
  "education_score": 75,
  "comment": "Briefly explain the main matches, gaps, and whether the candidate should continue in the hiring process.",
  "interview_questions": [
    "Ask about a key project or responsibility relevant to the JD.",
    "Ask about a missing or uncertain skill from the resume."
  ]
}

Resume text:
__RESUME_TEXT__

Job description:
__JD_TEXT__
"""


def call_json_model(
    system_prompt: str,
    user_prompt: str,
    schema_model: Type[T],
    max_retries: int = 2,
) -> AiResult[T]:
    settings = get_settings()
    if not settings.anthropic_auth_token:
        raise ConfigError(
            "ANTHROPIC_AUTH_TOKEN is not set. Please add it to .env or use --mock."
        )

    client = Anthropic(
        api_key=settings.anthropic_auth_token,
        base_url=settings.anthropic_base_url,
        http_client=httpx.Client(trust_env=False, timeout=60.0),
    )

    messages: List[dict] = [{"role": "user", "content": user_prompt}]
    last_error: Optional[str] = None

    for attempt in range(max_retries + 1):
        try:
            response = client.messages.create(
                model=settings.anthropic_model,
                max_tokens=2048,
                system=system_prompt,
                messages=messages,
            )
        except Exception as exc:
            raise AiError(f"AI request failed: {exc}") from exc

        raw_text = _message_text(response)
        try:
            parsed = extract_json_object(raw_text)
            return AiResult(
                data=schema_model.model_validate(parsed),
                usage=_token_usage(response),
            )
        except (JsonResponseError, ValidationError) as exc:
            last_error = str(exc)
            if attempt >= max_retries:
                break

            messages.append({"role": "assistant", "content": raw_text})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Your previous response did not match the required JSON "
                        f"format. Error: {last_error}\n\n"
                        "Return a corrected valid JSON object only. Do not include "
                        "Markdown code fences or explanation text."
                    ),
                }
            )

    raise JsonResponseError(
        f"AI returned invalid JSON after {max_retries} retries: {last_error}"
    )


def extract_resume_info(resume_text: str) -> AiResult[ResumeInfo]:
    return call_json_model(
        system_prompt=EXTRACT_SYSTEM_PROMPT,
        user_prompt=build_extract_user_prompt(resume_text),
        schema_model=ResumeInfo,
    )


def score_resume_match(resume_text: str, jd_text: str) -> AiResult[ScoreDraft]:
    return call_json_model(
        system_prompt=SCORE_SYSTEM_PROMPT,
        user_prompt=build_score_user_prompt(resume_text, jd_text),
        schema_model=ScoreDraft,
    )


def build_extract_user_prompt(resume_text: str) -> str:
    return EXTRACT_USER_PROMPT.replace("__RESUME_TEXT__", resume_text)


def build_score_user_prompt(resume_text: str, jd_text: str) -> str:
    return (
        SCORE_USER_PROMPT.replace("__RESUME_TEXT__", resume_text).replace(
            "__JD_TEXT__", jd_text
        )
    )


def _message_text(response: object) -> str:
    parts: List[str] = []
    for block in getattr(response, "content", []):
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts).strip()


def _token_usage(response: object) -> Optional[TokenUsage]:
    usage = getattr(response, "usage", None)
    if usage is None:
        return None

    input_tokens = getattr(usage, "input_tokens", None)
    output_tokens = getattr(usage, "output_tokens", None)
    if input_tokens is None or output_tokens is None:
        return None

    return TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens)
