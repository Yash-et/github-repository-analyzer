from src.core.config import Settings


def test_settings_without_github_token(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    result = Settings.from_env()

    assert result.github_token is None


def test_settings_with_github_token(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")

    result = Settings.from_env()

    assert result.github_token == "test-token"


def test_settings_strips_token_whitespace(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "  test-token  ")

    result = Settings.from_env()

    assert result.github_token == "test-token"


def test_default_app_name():
    result = Settings.from_env()

    assert result.app_name == "GitHub Repository Analyzer"
