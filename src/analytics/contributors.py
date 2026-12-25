
from typing import Any


def analyze_contributors(
    contributors: list[dict[str, Any]],
) -> dict[str, Any]:
    valid_contributors = [
        item
        for item in contributors
        if isinstance(item.get("contributions"), int)
        and not isinstance(item.get("contributions"), bool)
        and item["contributions"] >= 0
        and item.get("login")
    ]

    valid_contributors.sort(
        key=lambda item: item["contributions"],
        reverse=True,
    )

    total_contributions = sum(
        item["contributions"] for item in valid_contributors
    )

    rankings = []

    for item in valid_contributors:
        contributions = item["contributions"]

        rankings.append(
            {
                "login": item["login"],
                "contributions": contributions,
                "percentage": (
                    round(contributions / total_contributions * 100, 2)
                    if total_contributions
                    else 0.0
                ),
                "avatar_url": item.get("avatar_url"),
                "html_url": item.get("html_url"),
            }
        )

    return {
        "total_contributors": len(rankings),
        "total_contributions": total_contributions,
        "rankings": rankings,
    }
