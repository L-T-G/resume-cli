import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    anthropic_base_url: str
    anthropic_auth_token: Optional[str]
    anthropic_model: str


def get_settings() -> Settings:
    load_dotenv()

    return Settings(
        anthropic_base_url=os.getenv(
            "ANTHROPIC_BASE_URL", "https://api.deepseek.com/anthropic"
        ),
        anthropic_auth_token=os.getenv("ANTHROPIC_AUTH_TOKEN"),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "deepseek-v4-pro[1m]"),
    )
