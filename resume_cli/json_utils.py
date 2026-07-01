import json
from typing import Any, Dict

from resume_cli.errors import JsonResponseError


def extract_json_object(raw_text: str) -> Dict[str, Any]:
    """Extract and parse the first JSON object from an AI text response."""
    text = raw_text.strip()
    if not text:
        raise JsonResponseError("AI returned an empty response.")

    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise JsonResponseError("AI response does not contain a JSON object.")

    json_text = text[start : end + 1]
    try:
        parsed = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise JsonResponseError(f"AI returned invalid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise JsonResponseError("AI JSON response must be an object.")

    return parsed
