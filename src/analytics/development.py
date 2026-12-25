from typing import Any

from src.analytics.issues import analyze_issues
from src.analytics.pull_requests import analyze_pull_requests
from src.api.github_client import GitHubClient
from src.api.repository_url import parse_repository_url
from src.core.config import settings


def get_github_client(client: GitHubClient | None = None) -> GitHubClient:
    return client or GitHubClient(token=settings.github_token)


def analyze_repository_commits(
    repository_url: str,
    client: GitHubClient | None = None,
) -> list[dict[str, Any]]:
    owner, repository = parse_repository_url(repository_url)
    return get_github_client(client).get_commits(owner, repository)


def analyze_repository_contributors(
    repository_url: str,
    client: GitHubClient | None = None,
) -> list[dict[str, Any]]:
    owner, repository = parse_repository_url(repository_url)
    return get_github_client(client).get_contributors(owner, repository)


def analyze_repository_issues(
    repository_url: str,
    client: GitHubClient | None = None,
) -> dict[str, Any]:
    owner, repository = parse_repository_url(repository_url)
    issues = get_github_client(client).get_issues(owner, repository)
    return analyze_issues(issues)


def analyze_repository_pull_requests(
    repository_url: str,
    client: GitHubClient | None = None,
) -> dict[str, Any]:
    owner, repository = parse_repository_url(repository_url)
    pull_requests = get_github_client(client).get_pull_requests(
        owner,
        repository,
    )
    return analyze_pull_requests(pull_requests)