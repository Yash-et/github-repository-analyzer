
from typing import Any

import requests

GITHUB_API_URL = "https://api.github.com"
REQUEST_TIMEOUT = 15
PER_PAGE = 100
MAX_ANALYTICS_PAGES = 5


class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""


class RepositoryNotFoundError(GitHubAPIError):
    """Raised when a repository cannot be found or accessed."""


class RateLimitExceededError(GitHubAPIError):
    """Raised when the GitHub API rate limit is exceeded."""


class GitHubAuthenticationError(GitHubAPIError):
    """Raised when GitHub authentication fails."""


class GitHubClient:
    def __init__(
        self,
        token: str | None = None,
        session: requests.Session | None = None,
    ) -> None:
        self.session = session or requests.Session()

        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def _get_json(
        self,
        url: str,
        params: dict[str, str | int] | None = None,
    ) -> Any:
        try:
            if params is None:
                response = self.session.get(
                    url,
                    headers=self.headers,
                    timeout=REQUEST_TIMEOUT,
                )
            else:
                response = self.session.get(
                    url,
                    headers=self.headers,
                    timeout=REQUEST_TIMEOUT,
                    params=params,
                )
        except requests.Timeout as exc:
            raise GitHubAPIError("GitHub API request timed out.") from exc
        except requests.RequestException as exc:
            raise GitHubAPIError(f"Unable to connect to GitHub: {exc}") from exc

        if response.status_code == 404:
            raise RepositoryNotFoundError("Repository not found or inaccessible.")

        if response.status_code == 401:
            raise GitHubAuthenticationError(
                "GitHub authentication failed. Check your token."
            )

        if response.status_code == 403:
            if (
                response.headers.get("X-RateLimit-Remaining") == "0"
                or "rate limit" in response.text.lower()
            ):
                reset = response.headers.get("X-RateLimit-Reset")
                message = "GitHub API rate limit exceeded."

                if reset:
                    message += f" Reset timestamp: {reset}."

                raise RateLimitExceededError(message)

            raise GitHubAPIError(
                f"GitHub denied the API request: {response.text[:500]}"
            )

        if not response.ok:
            raise GitHubAPIError(
                f"GitHub API returned HTTP {response.status_code}."
            )

        try:
            return response.json()
        except ValueError as exc:
            raise GitHubAPIError("GitHub returned an invalid JSON response.") from exc

    def get_repository(
        self,
        owner: str,
        repository: str,
    ) -> dict[str, Any]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}"
        data = self._get_json(url)

        if not isinstance(data, dict):
            raise GitHubAPIError("Unexpected repository response format.")

        return data

    def get_languages(
        self,
        owner: str,
        repository: str,
    ) -> dict[str, int]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/languages"
        data = self._get_json(url)

        if not isinstance(data, dict):
            raise GitHubAPIError("Unexpected language response format.")

        if any(not isinstance(value, int) or value < 0 for value in data.values()):
            raise GitHubAPIError("Invalid language statistics returned by GitHub.")

        return data

    def get_commits(
        self,
        owner: str,
        repository: str,
        max_pages: int = MAX_ANALYTICS_PAGES,
    ) -> list[dict[str, Any]]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        if not 1 <= max_pages <= MAX_ANALYTICS_PAGES:
            raise ValueError(
                f"max_pages must be between 1 and {MAX_ANALYTICS_PAGES}."
            )

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/commits"
        commits: list[dict[str, Any]] = []

        for page in range(1, max_pages + 1):
            data = self._get_json(
                url,
                params={"per_page": PER_PAGE, "page": page},
            )

            if not isinstance(data, list):
                raise GitHubAPIError("Unexpected commit response format.")

            if any(not isinstance(commit, dict) for commit in data):
                raise GitHubAPIError("Invalid commit data returned by GitHub.")

            commits.extend(data)

            if len(data) < PER_PAGE:
                break

        return commits

    
    def get_contributors(
        self,
        owner: str,
        repository: str,
        max_pages: int = MAX_ANALYTICS_PAGES,
    ) -> list[dict[str, Any]]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        if not 1 <= max_pages <= MAX_ANALYTICS_PAGES:
            raise ValueError(
                f"max_pages must be between 1 and {MAX_ANALYTICS_PAGES}."
            )

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/contributors"
        contributors: list[dict[str, Any]] = []

        for page in range(1, max_pages + 1):
            data = self._get_json(
                url,
                params={"per_page": PER_PAGE, "page": page},
            )

            if not isinstance(data, list):
                raise GitHubAPIError("Unexpected contributor response format.")

            if any(not isinstance(item, dict) for item in data):
                raise GitHubAPIError("Invalid contributor data returned by GitHub.")

            contributors.extend(data)

            if len(data) < PER_PAGE:
                break

        return contributors

    def _get_paginated_items(
        self,
        url: str,
        resource_name: str,
        state: str = "all",
        max_pages: int = MAX_ANALYTICS_PAGES,
    ) -> list[dict[str, Any]]:
        if not 1 <= max_pages <= MAX_ANALYTICS_PAGES:
            raise ValueError(
                f"max_pages must be between 1 and {MAX_ANALYTICS_PAGES}."
            )

        if state not in {"open", "closed", "all"}:
            raise ValueError("State must be open, closed, or all.")

        items: list[dict[str, Any]] = []

        for page in range(1, max_pages + 1):
            data = self._get_json(
                url,
                params={
                    "per_page": PER_PAGE,
                    "page": page,
                    "state": state,
                },
            )

            if not isinstance(data, list):
                raise GitHubAPIError(
                    f"Unexpected {resource_name} response format."
                )

            if any(not isinstance(item, dict) for item in data):
                raise GitHubAPIError(
                    f"Invalid {resource_name} data returned by GitHub."
                )

            items.extend(data)

            if len(data) < PER_PAGE:
                break

        return items

    def get_issues(
        self,
        owner: str,
        repository: str,
        state: str = "all",
        max_pages: int = MAX_ANALYTICS_PAGES,
    ) -> list[dict[str, Any]]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/issues"

        return self._get_paginated_items(
            url,
            "issue",
            state,
            max_pages,
        )

    def get_pull_requests(
        self,
        owner: str,
        repository: str,
        state: str = "all",
        max_pages: int = MAX_ANALYTICS_PAGES,
    ) -> list[dict[str, Any]]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/pulls"

        return self._get_paginated_items(
            url,
            "pull request",
            state,
            max_pages,
        )

    def get_contents(
        self,
        owner: str,
        repository: str,
        path: str = "",
    ) -> list[dict[str, Any]] | dict[str, Any]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        from urllib.parse import quote

        encoded_path = quote(path.strip("/"), safe="/")
        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/contents"

        if encoded_path:
            url = f"{url}/{encoded_path}"

        data = self._get_json(url)

        if isinstance(data, list):
            if any(not isinstance(item, dict) for item in data):
                raise GitHubAPIError("Invalid repository contents returned.")

            return data

        if isinstance(data, dict):
            return data

        raise GitHubAPIError("Unexpected repository contents response format.")

    def get_readme(
        self,
        owner: str,
        repository: str,
    ) -> dict[str, Any]:
        if not owner or not repository:
            raise ValueError("Owner and repository are required.")

        url = f"{GITHUB_API_URL}/repos/{owner}/{repository}/readme"
        data = self._get_json(url)

        if not isinstance(data, dict):
            raise GitHubAPIError("Unexpected README response format.")

        if not isinstance(data.get("content"), str):
            raise GitHubAPIError("README content is missing or invalid.")

        return data