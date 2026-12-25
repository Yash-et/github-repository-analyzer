
from collections import Counter
from datetime import UTC, datetime
from typing import Any


def analyze_commit_activity(
    commits: list[dict[str, Any]],
) -> dict[str, Any]:
    daily_counts: Counter[str] = Counter()
    monthly_counts: Counter[str] = Counter()
    contributors: set[str] = set()

    valid_commit_count = 0

    for item in commits:
        commit_data = item.get("commit") or {}
        author_data = commit_data.get("author") or {}
        date_value = author_data.get("date")

        if date_value:
            try:
                commit_date = datetime.fromisoformat(
                    date_value.replace("Z", "+00:00")
                )

                if commit_date.tzinfo is None:
                    commit_date = commit_date.replace(tzinfo=UTC)

                commit_date = commit_date.astimezone(UTC)

            except (ValueError, AttributeError):
                continue

            daily_key = commit_date.date().isoformat()
            monthly_key = commit_date.strftime("%Y-%m")

            daily_counts[daily_key] += 1
            monthly_counts[monthly_key] += 1
            valid_commit_count += 1

        github_author = item.get("author") or {}
        contributor = github_author.get("login")

        if contributor:
            contributors.add(contributor)

    active_days = len(daily_counts)

    return {
        "total_commits": valid_commit_count,
        "daily_activity": [
            {"date": date, "commits": count}
            for date, count in sorted(daily_counts.items())
        ],
        "monthly_activity": [
            {"month": month, "commits": count}
            for month, count in sorted(monthly_counts.items())
        ],
        "unique_contributors": len(contributors),
        "average_commits_per_active_day": (
            round(valid_commit_count / active_days, 2)
            if active_days
            else 0.0
        ),
    }
