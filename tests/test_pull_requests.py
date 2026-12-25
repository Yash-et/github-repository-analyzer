from src.analytics.pull_requests import analyze_pull_requests


def test_analyze_pull_requests():
    result = analyze_pull_requests(
        [
            {"number": 1, "state": "open", "merged_at": None},
            {
                "number": 2,
                "state": "closed",
                "merged_at": "2026-12-25T10:00:00Z",
            },
            {"number": 3, "state": "closed", "merged_at": None},
        ]
    )

    assert result["total"] == 3
    assert result["open"] == 1
    assert result["closed"] == 2
    assert result["merged"] == 1


def test_analyze_pull_requests_empty():
    result = analyze_pull_requests([])

    assert result["total"] == 0
    assert result["merged"] == 0