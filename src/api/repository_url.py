import re
from urllib.parse import urlparse

GITHUB_DOMAIN = "github.com"

REPOSITORY_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


class InvalidRepositoryURLError(ValueError):
    """Raised when a GitHub repository URL is invalid."""


def parse_repository_url(url: str) -> tuple[str, str]:
    if not isinstance(url, str) or not url.strip():
        raise InvalidRepositoryURLError("Please enter a GitHub repository URL.")

    value = url.strip()

    if "://" not in value:
        value = f"https://{value}"

    try:
        parsed = urlparse(value)
    except ValueError as exc:
        raise InvalidRepositoryURLError("Invalid GitHub repository URL.") from exc

    if (
        parsed.scheme != "https"
        or parsed.netloc.lower() != GITHUB_DOMAIN
        or parsed.query
        or parsed.fragment
    ):
        raise InvalidRepositoryURLError(
            "Please provide a valid github.com repository URL."
        )

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2:
        raise InvalidRepositoryURLError(
            "URL must contain an owner and repository name."
        )

    owner, repository = parts

    if not REPOSITORY_NAME_PATTERN.fullmatch(
        owner
    ) or not REPOSITORY_NAME_PATTERN.fullmatch(repository):
        raise InvalidRepositoryURLError("Invalid repository owner or name.")

    if repository.lower().endswith(".git"):
        repository = repository[:-4]

    if not repository:
        raise InvalidRepositoryURLError("Repository name cannot be empty.")

    return owner, repository
