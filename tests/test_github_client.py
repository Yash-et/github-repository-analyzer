from unittest.mock import Mock

import pytest
import requests

from src.api.github_client import (
    MAX_ANALYTICS_PAGES,
    GitHubAPIError,
    GitHubAuthenticationError,
    GitHubClient,
    RateLimitExceededError,
    RepositoryNotFoundError,
)


def make_response(
    status_code=200,
    data=None,
    headers=None,
    text="",
):
    response = Mock()
    response.status_code = status_code
    response.ok = 200 <= status_code < 400
    response.headers = headers or {}
    response.text = text
    response.json.return_value = (
        data
        if data is not None
        else {
            "full_name": "owner/repo",
            "stargazers_count": 100,
        }
    )
    return response


def test_get_repository_success():
    session = Mock()
    session.get.return_value = make_response()

    client = GitHubClient(session=session)

    result = client.get_repository("owner", "repo")

    assert result["full_name"] == "owner/repo"

    session.get.assert_called_once_with(
        "https://api.github.com/repos/owner/repo",
        headers=client.headers,
        timeout=15,
    )


def test_token_authentication():
    client = GitHubClient(token="test-token")

    assert client.headers["Authorization"] == "Bearer test-token"


def test_public_access_without_token():
    client = GitHubClient()

    assert "Authorization" not in client.headers


def test_repository_not_found():
    session = Mock()
    session.get.return_value = make_response(404)

    client = GitHubClient(session=session)

    with pytest.raises(RepositoryNotFoundError):
        client.get_repository("owner", "missing")


def test_authentication_error():
    session = Mock()
    session.get.return_value = make_response(401)

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAuthenticationError):
        client.get_repository("owner", "repo")


def test_rate_limit_error():
    session = Mock()
    session.get.return_value = make_response(
        403,
        headers={"X-RateLimit-Remaining": "0"},
    )

    client = GitHubClient(session=session)

    with pytest.raises(RateLimitExceededError):
        client.get_repository("owner", "repo")


def test_generic_forbidden_error():
    session = Mock()
    session.get.return_value = make_response(403)

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError):
        client.get_repository("owner", "repo")


def test_server_error():
    session = Mock()
    session.get.return_value = make_response(500)

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError):
        client.get_repository("owner", "repo")


def test_request_timeout():
    session = Mock()
    session.get.side_effect = requests.Timeout

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="timed out"):
        client.get_repository("owner", "repo")


def test_connection_error():
    session = Mock()
    session.get.side_effect = requests.ConnectionError

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unable to connect"):
        client.get_repository("owner", "repo")


def test_invalid_repository_arguments():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_repository("", "repo")


def test_get_languages_success():
    session = Mock()
    response = make_response(
        data={
            "Python": 8000,
            "JavaScript": 2000,
        }
    )
    session.get.return_value = response

    client = GitHubClient(session=session)

    result = client.get_languages("owner", "repo")

    assert result == {
        "Python": 8000,
        "JavaScript": 2000,
    }

    session.get.assert_called_once()


def test_get_languages_empty_repository():
    session = Mock()
    session.get.return_value = make_response(data={})

    client = GitHubClient(session=session)

    assert client.get_languages("owner", "repo") == {}


def test_get_languages_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data=[])

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError):
        client.get_languages("owner", "repo")


def test_get_languages_invalid_byte_count():
    session = Mock()
    session.get.return_value = make_response(data={"Python": -100})

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError):
        client.get_languages("owner", "repo")


def test_get_languages_timeout():
    session = Mock()
    session.get.side_effect = requests.Timeout

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="timed out"):
        client.get_languages("owner", "repo")

def make_commit(sha):
    return {
        "sha": sha,
        "commit": {
            "message": f"Commit {sha}",
            "author": {
                "name": "Test Author",
                "date": "2026-12-25T10:00:00Z",
            },
        },
        "author": {
            "login": "test-user",
        },
    }


def test_get_commits_success():
    session = Mock()
    session.get.return_value = make_response(
        data=[make_commit("abc123"), make_commit("def456")]
    )

    client = GitHubClient(session=session)

    result = client.get_commits("owner", "repo")

    assert len(result) == 2
    assert result[0]["sha"] == "abc123"
    assert result[1]["sha"] == "def456"

    session.get.assert_called_once_with(
        "https://api.github.com/repos/owner/repo/commits",
        headers=client.headers,
        timeout=15,
        params={"per_page": 100, "page": 1},
    )


def test_get_commits_pagination():
    session = Mock()

    first_page = [make_commit(f"commit-{i}") for i in range(100)]
    second_page = [make_commit("commit-100")]

    session.get.side_effect = [
        make_response(data=first_page),
        make_response(data=second_page),
    ]

    client = GitHubClient(session=session)

    result = client.get_commits("owner", "repo")

    assert len(result) == 101
    assert session.get.call_count == 2


def test_get_commits_stops_at_page_limit():
    session = Mock()
    session.get.return_value = make_response(
        data=[make_commit("abc123")]
    )

    client = GitHubClient(session=session)

    result = client.get_commits(
        "owner",
        "repo",
        max_pages=MAX_ANALYTICS_PAGES,
    )

    assert len(result) == 1
    assert session.get.call_count == 1


def test_get_commits_empty_history():
    session = Mock()
    session.get.return_value = make_response(data=[])

    client = GitHubClient(session=session)

    assert client.get_commits("owner", "repo") == []


def test_get_commits_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data={})

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unexpected commit response"):
        client.get_commits("owner", "repo")


def test_get_commits_invalid_commit_entry():
    session = Mock()
    session.get.return_value = make_response(data=["invalid"])

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Invalid commit data"):
        client.get_commits("owner", "repo")


def test_get_commits_invalid_page_limit():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_commits("owner", "repo", max_pages=0)

    with pytest.raises(ValueError):
        client.get_commits(
            "owner",
            "repo",
            max_pages=MAX_ANALYTICS_PAGES + 1,
        )


def test_get_commits_invalid_arguments():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_commits("", "repo")


def make_contributor(login, contributions):
    return {
        "login": login,
        "contributions": contributions,
        "avatar_url": f"https://github.com/{login}.png",
        "html_url": f"https://github.com/{login}",
    }


def test_get_contributors_success():
    session = Mock()
    session.get.return_value = make_response(
        data=[
            make_contributor("alice", 80),
            make_contributor("bob", 20),
        ]
    )

    client = GitHubClient(session=session)

    result = client.get_contributors("owner", "repo")

    assert len(result) == 2
    assert result[0]["login"] == "alice"
    assert result[1]["contributions"] == 20
    assert session.get.call_count == 1


def test_get_contributors_pagination():
    session = Mock()

    first_page = [
        make_contributor(f"user-{i}", 10)
        for i in range(100)
    ]
    second_page = [make_contributor("last-user", 5)]

    session.get.side_effect = [
        make_response(data=first_page),
        make_response(data=second_page),
    ]

    client = GitHubClient(session=session)

    result = client.get_contributors("owner", "repo")

    assert len(result) == 101
    assert session.get.call_count == 2


def test_get_contributors_empty():
    session = Mock()
    session.get.return_value = make_response(data=[])

    client = GitHubClient(session=session)

    assert client.get_contributors("owner", "repo") == []


def test_get_contributors_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data={})

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unexpected contributor response"):
        client.get_contributors("owner", "repo")


def test_get_contributors_invalid_entry():
    session = Mock()
    session.get.return_value = make_response(data=["invalid"])

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Invalid contributor data"):
        client.get_contributors("owner", "repo")


def test_get_contributors_invalid_arguments():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_contributors("", "repo")

    with pytest.raises(ValueError):
        client.get_contributors("owner", "repo", max_pages=0)

# M-5-Tests
def make_issue(number, title="Test issue"):
    return {
        "number": number,
        "title": title,
        "state": "open",
        "html_url": f"https://github.com/owner/repo/issues/{number}",
    }


def make_pull_request(number, title="Test PR"):
    return {
        "number": number,
        "title": title,
        "state": "open",
        "html_url": f"https://github.com/owner/repo/pull/{number}",
    }


@pytest.mark.parametrize(
    ("method_name", "endpoint", "factory"),
    [
        ("get_issues", "issues", make_issue),
        ("get_pull_requests", "pulls", make_pull_request),
    ],
)
def test_get_issues_and_pull_requests_success(
    method_name,
    endpoint,
    factory,
):
    session = Mock()
    session.get.return_value = make_response(
        data=[factory(1), factory(2)]
    )

    client = GitHubClient(session=session)
    method = getattr(client, method_name)

    result = method("owner", "repo")

    assert len(result) == 2
    assert result[0]["number"] == 1

    session.get.assert_called_once_with(
        f"https://api.github.com/repos/owner/repo/{endpoint}",
        headers=client.headers,
        timeout=15,
        params={"per_page": 100, "page": 1, "state": "all"},
    )


@pytest.mark.parametrize(
    "method_name",
    ["get_issues", "get_pull_requests"],
)
def test_issue_endpoints_pagination(method_name):
    session = Mock()

    session.get.side_effect = [
        make_response(
            data=[make_issue(i) for i in range(100)]
        ),
        make_response(data=[make_issue(101)]),
    ]

    client = GitHubClient(session=session)
    result = getattr(client, method_name)("owner", "repo")

    assert len(result) == 101
    assert session.get.call_count == 2


@pytest.mark.parametrize(
    "method_name",
    ["get_issues", "get_pull_requests"],
)
def test_issue_endpoints_state_filter(method_name):
    session = Mock()
    session.get.return_value = make_response(data=[])

    client = GitHubClient(session=session)

    getattr(client, method_name)(
        "owner",
        "repo",
        state="closed",
    )

    assert session.get.call_args.kwargs["params"]["state"] == "closed"


@pytest.mark.parametrize(
    "method_name",
    ["get_issues", "get_pull_requests"],
)
def test_issue_endpoints_invalid_arguments(method_name):
    client = GitHubClient()

    with pytest.raises(ValueError):
        getattr(client, method_name)("", "repo")


@pytest.mark.parametrize(
    "method_name",
    ["get_issues", "get_pull_requests"],
)
def test_issue_endpoints_invalid_state(method_name):
    client = GitHubClient()

    with pytest.raises(ValueError, match="State"):
        getattr(client, method_name)(
            "owner",
            "repo",
            state="invalid",
        )


@pytest.mark.parametrize(
    "method_name",
    ["get_issues", "get_pull_requests"],
)
def test_issue_endpoints_invalid_page_limit(method_name):
    client = GitHubClient()

    with pytest.raises(ValueError):
        getattr(client, method_name)(
            "owner",
            "repo",
            max_pages=MAX_ANALYTICS_PAGES + 1,
        )


def test_issue_endpoint_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data={})

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unexpected issue response"):
        client.get_issues("owner", "repo")


def test_issue_endpoint_invalid_entry():
    session = Mock()
    session.get.return_value = make_response(data=["invalid"])

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Invalid issue data"):
        client.get_issues("owner", "repo")


def test_get_contents_root():
    session = Mock()
    session.get.return_value = make_response(
        data=[
            {
                "name": "src",
                "path": "src",
                "type": "dir",
            },
            {
                "name": "README.md",
                "path": "README.md",
                "type": "file",
            },
        ]
    )

    client = GitHubClient(session=session)
    result = client.get_contents("owner", "repo")

    assert len(result) == 2
    assert result[0]["name"] == "src"
    assert session.get.call_args.args[0] == (
        "https://api.github.com/repos/owner/repo/contents"
    )


def test_get_contents_nested_path():
    session = Mock()
    session.get.return_value = make_response(
        data=[
            {
                "name": "main.py",
                "path": "src/main.py",
                "type": "file",
            }
        ]
    )

    client = GitHubClient(session=session)
    result = client.get_contents("owner", "repo", "src")

    assert result[0]["path"] == "src/main.py"
    assert session.get.call_args.args[0].endswith("/contents/src")


def test_get_contents_single_file():
    session = Mock()
    session.get.return_value = make_response(
        data={
            "name": "main.py",
            "path": "src/main.py",
            "type": "file",
        }
    )

    client = GitHubClient(session=session)
    result = client.get_contents(
        "owner",
        "repo",
        "src/main.py",
    )

    assert result["name"] == "main.py"


def test_get_contents_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data="invalid")

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unexpected repository contents"):
        client.get_contents("owner", "repo")


def test_get_readme_success():
    session = Mock()
    session.get.return_value = make_response(
        data={
            "name": "README.md",
            "content": "SGVsbG8gV29ybGQ=",
            "encoding": "base64",
            "type": "file",
        }
    )

    client = GitHubClient(session=session)
    result = client.get_readme("owner", "repo")

    assert result["name"] == "README.md"
    assert result["content"] == "SGVsbG8gV29ybGQ="
    assert session.get.call_args.args[0].endswith("/readme")


def test_get_readme_invalid_response():
    session = Mock()
    session.get.return_value = make_response(data=[])

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="Unexpected README"):
        client.get_readme("owner", "repo")


def test_get_readme_missing_content():
    session = Mock()
    session.get.return_value = make_response(
        data={"name": "README.md"}
    )

    client = GitHubClient(session=session)

    with pytest.raises(GitHubAPIError, match="README content"):
        client.get_readme("owner", "repo")


def test_get_readme_invalid_arguments():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_readme("", "repo")


def test_get_contents_invalid_arguments():
    client = GitHubClient()

    with pytest.raises(ValueError):
        client.get_contents("", "repo")