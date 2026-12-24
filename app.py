import streamlit as st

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


def display_repository(data: dict) -> None:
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

    details_col1, details_col2 = st.columns(2)

    with details_col1:
        st.markdown("**Repository Details**")
        st.write(f"Owner: {data.get('owner', {}).get('login', 'Unknown')}")
        st.write(f"Default branch: {data.get('default_branch', 'Unknown')}")
        st.write(f"Visibility: {data.get('visibility', 'Unknown')}")
        st.write(f"Language: {data.get('language') or 'Not specified'}")

    with details_col2:
        st.markdown("**Repository Information**")
        st.write(f"Created: {data.get('created_at', 'Unknown')}")
        st.write(f"Last updated: {data.get('updated_at', 'Unknown')}")
        st.write(f"License: {(data.get('license') or {}).get('name', 'Not specified')}")
        st.write(f"Archived: {'Yes' if data.get('archived') else 'No'}")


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
    st.session_state.pop("repository_data", None)
    if st.button(
        "Analyze Repository",
        type="primary",
        disabled=not repository_url.strip(),
    ):
        try:
            with st.spinner("Fetching repository information..."):
                repository_data = analyze_repository(repository_url)

            st.session_state["repository_data"] = repository_data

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

    if repository_data:
        display_repository(repository_data)


if __name__ == "__main__":
    main()
