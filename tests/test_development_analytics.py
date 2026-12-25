from unittest.mock import Mock

import pytest

from src.analytics.development import (
    analyze_repository_commits,
    analyze_repository_contributors,
    analyze_repository_issues,
    analyze_repository_pull_requests,
)
from src.api.repository_url import InvalidRepositoryURLError


def test_analyze_repository_commits():
    client = Mock()
    client.get_commits.return_value = [{"sha": "abc123"}]

    result = analyze_repository_commits(
        "https://github.com/owner/repo",
        client=client,
    )

    assert result == [{"sha": "abc123"}]
    client.get_commits.assert_called_once_with("owner", "repo")


def test_analyze_repository_contributors():
    client = Mock()
    client.get_contributors.return_value = [
        {"login": "alice", "contributions": 10}
    ]

    result = analyze_repository_contributors(
        "https://github.com/owner/repo",
        client=client,
    )

    assert result == [{"login": "alice", "contributions": 10}]
    client.get_contributors.assert_called_once_with("owner", "repo")


def test_invalid_url_is_rejected_for_commits():
    with pytest.raises(InvalidRepositoryURLError):
        analyze_repository_commits("https://example.com/owner/repo")


def test_invalid_url_is_rejected_for_contributors():
    with pytest.raises(InvalidRepositoryURLError):
        analyze_repository_contributors("https://example.com/owner/repo")

def test_analyze_repository_issues():
    client = Mock()
    client.get_issues.return_value = [
        {"number": 1, "state": "open"},
        {"number": 2, "state": "closed"},
    ]

    result = analyze_repository_issues(
        "https://github.com/owner/repo",
        client,
    )

    assert result["total"] == 2
    assert result["open"] == 1
    assert result["closed"] == 1
    client.get_issues.assert_called_once_with("owner", "repo")


def test_analyze_repository_pull_requests():
    client = Mock()
    client.get_pull_requests.return_value = [
        {"number": 1, "state": "open", "merged_at": None},
        {
            "number": 2,
            "state": "closed",
            "merged_at": "2026-12-25T10:00:00Z",
        },
    ]

    result = analyze_repository_pull_requests(
        "https://github.com/owner/repo",
        client,
    )

    assert result["total"] == 2
    assert result["merged"] == 1
    client.get_pull_requests.assert_called_once_with("owner", "repo")