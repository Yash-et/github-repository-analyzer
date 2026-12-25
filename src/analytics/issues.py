from typing import Any


def analyze_issues(issues: list[dict[str, Any]]) -> dict[str, Any]:
    valid_issues = [
        issue
        for issue in issues
        if isinstance(issue.get("number"), int)
        and not isinstance(issue.get("number"), bool)
        and isinstance(issue.get("state"), str)
        and "pull_request" not in issue
    ]

    open_count = sum(issue["state"] == "open" for issue in valid_issues)
    closed_count = sum(issue["state"] == "closed" for issue in valid_issues)

    return {
        "total": len(valid_issues),
        "open": open_count,
        "closed": closed_count,
        "issues": valid_issues,
    }