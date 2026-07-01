from resume_cli.ai import build_extract_user_prompt, build_score_user_prompt


def test_build_extract_user_prompt_preserves_json_template() -> None:
    prompt = build_extract_user_prompt("张三 Python")

    assert '"name": "candidate name"' in prompt
    assert "张三 Python" in prompt


def test_build_score_user_prompt_preserves_json_template() -> None:
    prompt = build_score_user_prompt("简历文本", "JD 文本")

    assert '"skill_score": 88' in prompt
    assert '"interview_questions"' in prompt
    assert "简历文本" in prompt
    assert "JD 文本" in prompt
