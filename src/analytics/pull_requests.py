from typing import Any


def analyze_pull_requests(
    pull_requests: list[dict[str, Any]],
) -> dict[str, Any]:
    valid_prs = [
        pr
        for pr in pull_requests
        if isinstance(pr.get("number"), int)
        and not isinstance(pr.get("number"), bool)
        and isinstance(pr.get("state"), str)
    ]

    open_count = sum(pr["state"] == "open" for pr in valid_prs)
    closed_count = sum(pr["state"] == "closed" for pr in valid_prs)

    merged_count = sum(
        pr.get("merged_at") is not None
        for pr in valid_prs
    )

    return {
        "total": len(valid_prs),
        "open": open_count,
        "closed": closed_count,
        "merged": merged_count,
        "pull_requests": valid_prs,
    }