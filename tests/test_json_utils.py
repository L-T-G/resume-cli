from resume_cli.json_utils import extract_json_object


def test_extract_json_object_from_markdown_code_fence() -> None:
    raw = """```json
{
  "name": "Alice",
  "skills": ["Python"]
}
```"""

    assert extract_json_object(raw) == {
        "name": "Alice",
        "skills": ["Python"],
    }


def test_extract_json_object_ignores_surrounding_text() -> None:
    raw = 'Here is the result: {"name": "Alice"} Thanks.'

    assert extract_json_object(raw) == {"name": "Alice"}
