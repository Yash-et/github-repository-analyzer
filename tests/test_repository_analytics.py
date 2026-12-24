from unittest.mock import Mock

from src.analytics.repository import analyze_repository_languages


def test_analyze_repository_languages():
    client = Mock()

    client.get_languages.return_value = {
        "Python": 8000,
        "JavaScript": 2000,
    }

    result = analyze_repository_languages(
        "https://github.com/owner/repo",
        client=client,
    )

    assert result == {
        "Python": 8000,
        "JavaScript": 2000,
    }

    client.get_languages.assert_called_once_with(
        "owner",
        "repo",
    )


def test_analyze_repository_languages_with_trailing_slash():
    client = Mock()
    client.get_languages.return_value = {"Python": 100}

    result = analyze_repository_languages(
        "https://github.com/owner/repo/",
        client=client,
    )

    assert result == {"Python": 100}
