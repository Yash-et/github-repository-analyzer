import pytest

from src.api.repository_url import (
    InvalidRepositoryURLError,
    parse_repository_url,
)


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://github.com/streamlit/streamlit",
            ("streamlit", "streamlit"),
        ),
        (
            "https://github.com/pandas-dev/pandas/",
            ("pandas-dev", "pandas"),
        ),
        (
            "github.com/psf/requests",
            ("psf", "requests"),
        ),
        (
            "https://github.com/owner/repo.git",
            ("owner", "repo"),
        ),
    ],
)
def test_parse_valid_repository_urls(url, expected):
    assert parse_repository_url(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "https://google.com/owner/repo",
        "http://github.com/owner/repo",
        "https://github.com/owner",
        "https://github.com/owner/repo/issues",
        "https://github.com/owner/repo?tab=readme",
        "https://github.com/owner/repo#readme",
        "https://github.com/owner/repo/extra",
    ],
)
def test_reject_invalid_repository_urls(url):
    with pytest.raises(InvalidRepositoryURLError):
        parse_repository_url(url)
