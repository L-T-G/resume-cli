from resume_cli.ai import build_extract_user_prompt


def test_build_extract_user_prompt_preserves_json_template() -> None:
    prompt = build_extract_user_prompt("张三 Python")

    assert '"name": "candidate name"' in prompt
    assert "张三 Python" in prompt
