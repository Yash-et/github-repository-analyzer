from unittest.mock import Mock

import pytest

from src.api.repository_service import analyze_repository
from src.api.repository_url import InvalidRepositoryURLError


def test_analyze_repository_calls_github_client():
    client = Mock()

    client.get_repository.return_value = {
        "full_name": "streamlit/streamlit",
        "stargazers_count": 100,
    }

    result = analyze_repository(
        "https://github.com/streamlit/streamlit",
        client=client,
    )

    assert result["full_name"] == "streamlit/streamlit"

    client.get_repository.assert_called_once_with(
        "streamlit",
        "streamlit",
    )


def test_analyze_repository_rejects_invalid_url():
    client = Mock()

    with pytest.raises(InvalidRepositoryURLError):
        analyze_repository(
            "https://example.com/owner/repo",
            client=client,
        )

    client.get_repository.assert_not_called()


def test_analyze_repository_handles_trailing_slash():
    client = Mock()
    client.get_repository.return_value = {
        "full_name": "owner/repo",
    }

    result = analyze_repository(
        "https://github.com/owner/repo/",
        client=client,
    )

    assert result["full_name"] == "owner/repo"
    client.get_repository.assert_called_once_with("owner", "repo")
