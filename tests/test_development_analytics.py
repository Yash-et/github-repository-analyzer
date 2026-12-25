
from unittest.mock import Mock

import pytest

from src.analytics.development import (
    analyze_repository_commits,
    analyze_repository_contributors,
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
