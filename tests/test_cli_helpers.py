from resume_cli.cli import usage_message
from resume_cli.models import TokenUsage


def test_usage_message_formats_token_usage() -> None:
    assert (
        usage_message("[4/5]", TokenUsage(input_tokens=10, output_tokens=5))
        == "[4/5] Token usage: input=10, output=5, total=15"
    )


def test_usage_message_handles_missing_usage() -> None:
    assert usage_message("[4/5]", None) == "[4/5] Token usage: unavailable"
