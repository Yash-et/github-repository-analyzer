from src.analytics.issues import analyze_issues


def test_analyze_issues():
    result = analyze_issues(
        [
            {"number": 1, "state": "open"},
            {"number": 2, "state": "closed"},
            {
                "number": 3,
                "state": "open",
                "pull_request": {"url": "example"},
            },
        ]
    )

    assert result["total"] == 2
    assert result["open"] == 1
    assert result["closed"] == 1


def test_analyze_issues_empty():
    result = analyze_issues([])

    assert result["total"] == 0
    assert result["open"] == 0
    assert result["closed"] == 0