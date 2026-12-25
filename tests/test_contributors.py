
from src.analytics.contributors import analyze_contributors


def test_analyze_contributors():
    contributors = [
        {"login": "alice", "contributions": 80},
        {"login": "bob", "contributions": 20},
        {"login": "charlie", "contributions": 10},
    ]

    result = analyze_contributors(contributors)

    assert result["total_contributors"] == 3
    assert result["total_contributions"] == 110

    assert result["rankings"][0]["login"] == "alice"
    assert result["rankings"][0]["percentage"] == 72.73


def test_contributors_are_ranked_by_contributions():
    contributors = [
        {"login": "bob", "contributions": 10},
        {"login": "alice", "contributions": 50},
    ]

    result = analyze_contributors(contributors)

    assert [item["login"] for item in result["rankings"]] == [
        "alice",
        "bob",
    ]


def test_empty_contributors():
    result = analyze_contributors([])

    assert result["total_contributors"] == 0
    assert result["total_contributions"] == 0
    assert result["rankings"] == []


def test_invalid_contributors_are_ignored():
    contributors = [
        {"login": "alice", "contributions": 10},
        {"login": "bot", "contributions": -5},
        {"login": "unknown", "contributions": "invalid"},
        {"contributions": 20},
    ]

    result = analyze_contributors(contributors)

    assert result["total_contributors"] == 1
    assert result["total_contributions"] == 10


def test_zero_contributions():
    contributors = [
        {"login": "alice", "contributions": 0},
        {"login": "bob", "contributions": 0},
    ]

    result = analyze_contributors(contributors)

    assert result["total_contributions"] == 0
    assert all(
        item["percentage"] == 0
        for item in result["rankings"]
    )
