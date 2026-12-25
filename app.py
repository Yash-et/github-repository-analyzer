
import base64

import plotly.express as px
import streamlit as st

from src.analytics.commits import analyze_commit_activity
from src.analytics.contributors import analyze_contributors
from src.analytics.development import (
    analyze_repository_commits,
    analyze_repository_contributors,
    analyze_repository_issues,
    analyze_repository_pull_requests,
)
from src.analytics.language import (
    calculate_language_distribution,
    calculate_total_language_bytes,
    get_primary_language,
)
from src.analytics.repository import analyze_repository_languages
from src.api.github_client import (
    GitHubAPIError,
    GitHubAuthenticationError,
    GitHubClient,
    RateLimitExceededError,
    RepositoryNotFoundError,
)
from src.api.repository_service import analyze_repository
from src.api.repository_url import InvalidRepositoryURLError
from src.core.config import settings
from src.reports.generator import (
    generate_csv_report,
    generate_json_report,
)

st.set_page_config(
    page_title="GitHub Repository Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


def display_repository(
    data: dict,
    languages: dict[str, int],
    commits: list[dict],
    contributors: list[dict],
    issues: dict,
    pull_requests: dict,
) -> None:
    st.success(f"Successfully analyzed {data['full_name']}")
    st.subheader(data.get("name", "Repository"))
    st.write(data.get("description") or "No description available.")
    st.markdown(f"[View repository on GitHub]({data['html_url']})")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Stars", f"{data.get('stargazers_count', 0):,}")
    col2.metric("Forks", f"{data.get('forks_count', 0):,}")
    col3.metric("Watchers", f"{data.get('subscribers_count', 0):,}")
    col4.metric("Open Issues", f"{data.get('open_issues_count', 0):,}")

    st.divider()
    st.subheader("Repository Overview")

    details_col1, details_col2 = st.columns(2)

    with details_col1:
        st.markdown("**Repository Details**")
        st.write(f"Owner: {data.get('owner', {}).get('login', 'Unknown')}")
        st.write(f"Default branch: {data.get('default_branch', 'Unknown')}")
        st.write(f"Visibility: {data.get('visibility', 'Unknown')}")
        st.write(
            f"Primary language: {get_primary_language(languages) or 'Not specified'}"
        )

    with details_col2:
        st.markdown("**Repository Information**")
        st.write(f"Created: {data.get('created_at', 'Unknown')}")
        st.write(f"Last updated: {data.get('updated_at', 'Unknown')}")
        st.write(
            f"License: {(data.get('license') or {}).get('name', 'Not specified')}"
        )
        st.write(f"Archived: {'Yes' if data.get('archived') else 'No'}")
        st.write(f"Repository size: {data.get('size', 0):,} KB")

    st.divider()
    st.subheader("Programming Language Analytics")

    distribution = calculate_language_distribution(languages)
    total_bytes = calculate_total_language_bytes(languages)

    if not distribution:
        st.info("No programming language statistics available.")
    else:
        language_col1, language_col2 = st.columns(2)

        language_col1.metric("Languages Detected", len(distribution))
        language_col2.metric("Total Language Bytes", f"{total_bytes:,}")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.markdown("**Language Distribution**")

            pie_chart = px.pie(
                distribution,
                names="language",
                values="bytes",
                hole=0.45,
            )

            pie_chart.update_traces(textinfo="percent+label")
            st.plotly_chart(pie_chart, width="stretch")

        with chart_col2:
            st.markdown("**Language Composition**")

            bar_chart = px.bar(
                distribution,
                x="language",
                y="percentage",
                labels={
                    "language": "Programming Language",
                    "percentage": "Percentage (%)",
                },
            )

            st.plotly_chart(bar_chart, width="stretch")

        st.markdown("**Language Breakdown**")

        st.dataframe(
            distribution,
            use_container_width=True,
            hide_index=True,
        )

    st.divider()
    st.subheader("Commit Activity")

    activity = analyze_commit_activity(commits)

    commit_col1, commit_col2, commit_col3 = st.columns(3)

    commit_col1.metric("Analyzed Commits", activity["total_commits"])
    commit_col2.metric("Active Days", len(activity["daily_activity"]))
    commit_col3.metric(
        "Avg. Commits / Active Day",
        activity["average_commits_per_active_day"],
    )

    st.caption(
        "Commit analytics use up to 500 recent commits. "
        "Only commits with valid author dates are counted."
    )

    if activity["daily_activity"]:
        daily_col, monthly_col = st.columns(2)

        with daily_col:
            st.markdown("**Daily Commit Activity**")

            daily_chart = px.line(
                activity["daily_activity"],
                x="date",
                y="commits",
                markers=True,
                labels={"date": "Date", "commits": "Commits"},
            )

            st.plotly_chart(daily_chart, width="stretch")

        with monthly_col:
            st.markdown("**Monthly Commit Activity**")

            monthly_chart = px.bar(
                activity["monthly_activity"],
                x="month",
                y="commits",
                labels={"month": "Month", "commits": "Commits"},
            )

            st.plotly_chart(monthly_chart, width="stretch")

    else:
        st.info("No valid commit activity is available.")

    st.divider()
    st.subheader("Contributor Insights")

    contributor_data = analyze_contributors(contributors)

    contributor_col1, contributor_col2 = st.columns(2)

    contributor_col1.metric(
        "Contributors",
        contributor_data["total_contributors"],
    )

    contributor_col2.metric(
        "Total Contributions",
        f"{contributor_data['total_contributions']:,}",
    )

    st.caption(
        "Contributor statistics are GitHub's contribution counts, "
        "limited to the retrieved contributor pages."
    )

    if contributor_data["rankings"]:
        rankings = contributor_data["rankings"]

        st.markdown("**Top Contributors**")

        st.dataframe(
            [
                {
                    "Rank": index,
                    "Contributor": item["login"],
                    "Contributions": item["contributions"],
                    "Share (%)": item["percentage"],
                }
                for index, item in enumerate(rankings, start=1)
            ],
            width="stretch",
            hide_index=True,
        )

        contributor_chart = px.bar(
            rankings[:10],
            x="login",
            y="contributions",
            labels={
                "login": "Contributor",
                "contributions": "Contributions",
            },
            title="Top 10 Contributors",
        )

        st.plotly_chart(contributor_chart, width="stretch")

    else:
        st.info("No contributor statistics available.")

    # M5: Issues and Pull Requests Analytics
    st.divider()
    st.subheader("Issues & Pull Requests")

    issue_col1, issue_col2, issue_col3 = st.columns(3)

    issue_col1.metric("Total Issues", issues["total"])
    issue_col2.metric("Open Issues", issues["open"])
    issue_col3.metric("Closed Issues", issues["closed"])

    pr_col1, pr_col2, pr_col3, pr_col4 = st.columns(4)

    pr_col1.metric("Total PRs", pull_requests["total"])
    pr_col2.metric("Open PRs", pull_requests["open"])
    pr_col3.metric("Closed PRs", pull_requests["closed"])
    pr_col4.metric("Merged PRs", pull_requests["merged"])

    # M6: Report Downloads
    st.divider()
    st.subheader("Download Reports")
    st.caption(
        "Reports contain the data retrieved during this analysis. "
        "Commit, contributor, issue, and pull request records are subject "
        "to GitHub API pagination limits."
    )
    repository_name = data.get("name", "repository")

    report_data = {
        "repository": data,
        "languages": languages,
        "commits": commits,
        "contributors": contributors,
        "issues": issues,
        "pull_requests": pull_requests,
    }

    json_report = generate_json_report(report_data)

    st.download_button(
        label="Download Complete JSON Report",
        data=json_report,
        file_name=f"{repository_name}_analysis.json",
        mime="application/json",
        key="download_json_report",
    )

    language_records = [
        {"language": name, "bytes": count}
        for name, count in languages.items()
    ]

    csv_reports = {
        "Languages": language_records,
        "Commits": commits,
        "Contributors": contributors,
        "Issues": issues.get("issues", []),
        "Pull Requests": pull_requests.get("pull_requests", []),
    }

    csv_columns = st.columns(3)

    for index, (report_name, records) in enumerate(csv_reports.items()):
        with csv_columns[index % 3]:
            st.download_button(
                label=f"Download {report_name} CSV",
                data=generate_csv_report(records),
                file_name=(
                    f"{repository_name}_{report_name.lower().replace(' ', '_')}.csv"
                ),
                mime="text/csv",
                disabled=not records,
                key=f"download_{report_name.lower().replace(' ', '_')}_csv",
            )
            
    st.info (
        "Available exports: one complete JSON report and five CSV reports "
        "covering repository languages, commits, contributors, issues, "
        "and pull requests."
    )


def display_repository_explorer(
    owner: str,
    repository: str,
) -> None:
    st.divider()
    st.subheader("Repository Explorer")

    client = GitHubClient(token=settings.github_token)

    if "explorer_current_path" not in st.session_state:
        st.session_state["explorer_current_path"] = ""

    current_path = st.session_state["explorer_current_path"]

    if current_path:
        if st.button("⬆ Up one directory"):
            st.session_state["explorer_current_path"] = (
                current_path.rpartition("/")[0]
            )
            st.rerun()

    try:
        contents = client.get_contents(
            owner,
            repository,
            current_path,
        )

        if isinstance(contents, dict):
            contents = [contents]

        folders = [
            item for item in contents
            if item.get("type") == "dir"
        ]

        files = [
            item for item in contents
            if item.get("type") == "file"
        ]

        st.caption(f"Current path: /{current_path}")

        if folders:
            selected_folder = st.selectbox(
                "Select a folder",
                options=[item["name"] for item in folders],
            )

            if st.button("Open folder"):
                folder = next(
                    item for item in folders
                    if item["name"] == selected_folder
                )

                st.session_state["explorer_current_path"] = folder["path"]
                st.rerun()

        for item in files:
            st.markdown(
                f"[📄 {item['name']}]({item.get('html_url', '#')})"
            )

        if not folders and not files:
            st.info("This directory is empty.")

    except GitHubAPIError as exc:
        st.warning(f"Unable to load repository contents: {exc}")

    st.divider()
    st.subheader("README Preview")

    try:
        readme = client.get_readme(owner, repository)

        content = base64.b64decode(
            readme["content"]
        ).decode("utf-8", errors="replace")

        st.markdown(content)

    except RepositoryNotFoundError:
        st.info("This repository does not have a README file.")

    except GitHubAPIError as exc:
        st.warning(f"Unable to load README: {exc}")


def main() -> None:
    with st.sidebar:
        st.title("🔍 Repository Analyzer")
        st.caption("Repository intelligence dashboard")
        st.divider()
        st.subheader("Configuration")

        if settings.github_token:
            st.success("GitHub API token configured")
        else:
            st.info("Using GitHub public API access")

        st.divider()
        st.caption("Version 1.0.0")

    st.title("GitHub Repository Analyzer")

    st.markdown(
        """
        Analyze public GitHub repositories and discover meaningful
        insights about their code, contributors, development activity,
        and maintenance.
        """
    )

    st.divider()
    st.subheader("Analyze a Repository")

    repository_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/owner/repository",
    )

    if st.button(
        "Analyze Repository",
        type="primary",
        disabled=not repository_url.strip(),
    ):
        # Clear previous repository analytics
        for key in (
            "repository_data",
            "repository_languages",
            "repository_commits",
            "repository_contributors",
            "repository_issues",
            "repository_pull_requests",
        ):
            st.session_state.pop(key, None)

        try:
            with st.spinner("Analyzing repository..."):

                repository_data = analyze_repository(repository_url)

                language_data = analyze_repository_languages(
                    repository_url
                )

                commit_data = analyze_repository_commits(
                    repository_url
                )

                contributor_data = analyze_repository_contributors(
                    repository_url
                )

                # M5: Fetch Issues and Pull Requests
                issue_data = analyze_repository_issues(
                    repository_url
                )

                pull_request_data = analyze_repository_pull_requests(
                    repository_url
                )

            # Save analytics in session state
            st.session_state["repository_data"] = repository_data
            st.session_state["repository_languages"] = language_data
            st.session_state["repository_commits"] = commit_data
            st.session_state["repository_contributors"] = contributor_data
            st.session_state["repository_issues"] = issue_data
            st.session_state["repository_pull_requests"] = pull_request_data

            # Reset explorer when a new repository is analyzed
            st.session_state["explorer_current_path"] = ""

        except InvalidRepositoryURLError as exc:
            st.error(str(exc))

        except RepositoryNotFoundError as exc:
            st.error(str(exc))

        except GitHubAuthenticationError as exc:
            st.error(str(exc))

        except RateLimitExceededError as exc:
            st.warning(str(exc))

        except GitHubAPIError as exc:
            st.error(str(exc))

    # Display repository analytics
    repository_data = st.session_state.get("repository_data")

    if repository_data:
        display_repository(
            repository_data,
            st.session_state.get("repository_languages", {}),
            st.session_state.get("repository_commits", []),
            st.session_state.get("repository_contributors", []),
            st.session_state.get("repository_issues", {}),
            st.session_state.get("repository_pull_requests", {}),
        )

        # Repository Explorer
        owner = repository_data["owner"]["login"]
        repository = repository_data["name"]

        display_repository_explorer(owner, repository)


if __name__ == "__main__":
    main()
