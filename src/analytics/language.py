from typing import Any


def calculate_language_distribution(
    language_bytes: dict[str, int],
) -> list[dict[str, Any]]:
    if any(value < 0 for value in language_bytes.values()):
        raise ValueError("Language byte counts cannot be negative.")

    total_bytes = sum(language_bytes.values())

    if total_bytes == 0:
        return []

    distribution = [
        {
            "language": language,
            "bytes": byte_count,
            "percentage": round(
                byte_count / total_bytes * 100,
                2,
            ),
        }
        for language, byte_count in language_bytes.items()
        if byte_count > 0
    ]

    return sorted(
        distribution,
        key=lambda item: item["bytes"],
        reverse=True,
    )


def calculate_total_language_bytes(
    language_bytes: dict[str, int],
) -> int:
    if any(value < 0 for value in language_bytes.values()):
        raise ValueError("Language byte counts cannot be negative.")

    return sum(language_bytes.values())


def get_primary_language(
    language_bytes: dict[str, int],
) -> str | None:
    if any(value < 0 for value in language_bytes.values()):
        raise ValueError("Language byte counts cannot be negative.")

    if not language_bytes or max(language_bytes.values()) == 0:
        return None

    return max(
        language_bytes,
        key=language_bytes.get,
    )
