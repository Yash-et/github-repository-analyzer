import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    github_token: str | None
    app_name: str = "GitHub Repository Analyzer"

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("GITHUB_TOKEN", "").strip()

        return cls(
            github_token=token or None,
        )


settings = Settings.from_env()
