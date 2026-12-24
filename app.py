import streamlit as st

from src.core.config import settings

st.set_page_config(
    page_title="GitHub Repository Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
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

    st.button(
        "Analyze Repository",
        type="primary",
        disabled=not repository_url.strip(),
    )

    st.info(
        "Enter a public GitHub repository URL to get started. "
        "Repository analysis will be enabled in the upcoming milestones."
    )


if __name__ == "__main__":
    main()
