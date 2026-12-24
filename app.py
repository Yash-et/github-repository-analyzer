import plotly.express as px
import streamlit as st

from src.analytics.language import (
    calculate_language_distribution,
    calculate_total_language_bytes,
    get_primary_language,
)
from src.analytics.repository import analyze_repository_languages
from src.api.github_client import (
    GitHubAPIError,
    GitHubAuthenticationError,
    RateLimitExceededError,
    RepositoryNotFoundError,
)
from src.api.repository_service import analyze_repository
from src.api.repository_url import InvalidRepositoryURLError
from src.core.config import settings

st.set_page_config(
    page_title="GitHub Repository Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


def display_repository(
    data: dict,
    languages: dict[str, int],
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
        st.write(f"License: {(data.get('license') or {}).get('name', 'Not specified')}")
        st.write(f"Archived: {'Yes' if data.get('archived') else 'No'}")
        st.write(f"Repository size: {data.get('size', 0):,} KB")

    st.divider()

    st.subheader("Programming Language Analytics")

    distribution = calculate_language_distribution(languages)
    total_bytes = calculate_total_language_bytes(languages)

    if not distribution:
        st.info("No programming language statistics available.")
        return

    language_col1, language_col2 = st.columns(2)

    language_col1.metric("Languages Detected", len(distribution))
    language_col2.metric(
        "Total Language Bytes",
        f"{total_bytes:,}",
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Language Distribution**")

        pie_chart = px.pie(
            distribution,
            names="language",
            values="bytes",
            hole=0.45,
        )

        pie_chart.update_traces(
            textinfo="percent+label",
        )

        st.plotly_chart(
            pie_chart,
            use_container_width=True,
        )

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

        st.plotly_chart(
            bar_chart,
            use_container_width=True,
        )

    st.markdown("**Language Breakdown**")

    st.dataframe(
        distribution,
        use_container_width=True,
        hide_index=True,
    )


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
        st.session_state.pop("repository_data", None)
        st.session_state.pop("repository_languages", None)

        try:
            with st.spinner("Analyzing repository..."):
                repository_data = analyze_repository(repository_url)

                language_data = analyze_repository_languages(repository_url)

            st.session_state["repository_data"] = repository_data
            st.session_state["repository_languages"] = language_data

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

    repository_data = st.session_state.get("repository_data")
    repository_languages = st.session_state.get(
        "repository_languages",
        {},
    )

    if repository_data:
        display_repository(
            repository_data,
            repository_languages,
        )


if __name__ == "__main__":
    main()
