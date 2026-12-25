
from typing import Any

from src.api.github_client import GitHubClient
from src.api.repository_url import parse_repository_url
from src.core.config import settings


def analyze_repository_commits(
    repository_url: str,
    client: GitHubClient | None = None,
) -> list[dict[str, Any]]:
    owner, repository = parse_repository_url(repository_url)

    github_client = client or GitHubClient(
        token=settings.github_token,
    )

    return github_client.get_commits(owner, repository)


def analyze_repository_contributors(
    repository_url: str,
    client: GitHubClient | None = None,
) -> list[dict[str, Any]]:
    owner, repository = parse_repository_url(repository_url)

    github_client = client or GitHubClient(
        token=settings.github_token,
    )

    return github_client.get_contributors(owner, repository)
