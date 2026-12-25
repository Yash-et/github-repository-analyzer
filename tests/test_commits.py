
from src.analytics.commits import analyze_commit_activity


def make_commit(date, author="test-user"):
    return {
        "commit": {
            "author": {
                "date": date,
            }
        },
        "author": {
            "login": author,
        },
    }


def test_analyze_commit_activity():
    commits = [
        make_commit("2026-12-25T10:00:00Z", "alice"),
        make_commit("2026-12-25T12:00:00Z", "bob"),
        make_commit("2026-12-26T10:00:00Z", "alice"),
    ]

    result = analyze_commit_activity(commits)

    assert result["total_commits"] == 3
    assert result["unique_contributors"] == 2
    assert result["average_commits_per_active_day"] == 1.5
    assert result["daily_activity"] == [
        {"date": "2026-12-25", "commits": 2},
        {"date": "2026-12-26", "commits": 1},
    ]
    assert result["monthly_activity"] == [
        {"month": "2026-12", "commits": 3},
    ]


def test_empty_commit_activity():
    result = analyze_commit_activity([])

    assert result["total_commits"] == 0
    assert result["unique_contributors"] == 0
    assert result["daily_activity"] == []
    assert result["monthly_activity"] == []
    assert result["average_commits_per_active_day"] == 0.0


def test_invalid_commit_date_is_skipped():
    commits = [
        make_commit("invalid-date"),
        make_commit("2026-12-25T10:00:00Z"),
    ]

    result = analyze_commit_activity(commits)

    assert result["total_commits"] == 1


def test_missing_author_information():
    commits = [
        {"commit": {"author": {"date": "2026-12-25T10:00:00Z"}}},
    ]

    result = analyze_commit_activity(commits)

    assert result["total_commits"] == 1
    assert result["unique_contributors"] == 0
