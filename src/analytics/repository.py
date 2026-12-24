from typing import Any

from src.api.github_client import GitHubClient
from src.api.repository_url import parse_repository_url
from src.core.config import settings


def analyze_repository_languages(
    repository_url: str,
    client: GitHubClient | None = None,
) -> dict[str, Any]:
    owner, repository = parse_repository_url(repository_url)

    github_client = client or GitHubClient(
        token=settings.github_token,
    )

    return github_client.get_languages(owner, repository)
