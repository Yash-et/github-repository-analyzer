import pytest

from src.analytics.language import (
    calculate_language_distribution,
    calculate_total_language_bytes,
    get_primary_language,
)


def test_language_distribution():
    result = calculate_language_distribution(
        {
            "Python": 6000,
            "JavaScript": 3000,
            "HTML": 1000,
        }
    )

    assert len(result) == 3
    assert result[0]["language"] == "Python"
    assert result[0]["percentage"] == 60.0
    assert result[1]["percentage"] == 30.0
    assert result[2]["percentage"] == 10.0


def test_language_distribution_is_sorted():
    result = calculate_language_distribution(
        {
            "JavaScript": 200,
            "Python": 800,
        }
    )

    assert result[0]["language"] == "Python"
    assert result[1]["language"] == "JavaScript"


def test_empty_language_distribution():
    assert calculate_language_distribution({}) == []


def test_total_language_bytes():
    assert calculate_total_language_bytes({"Python": 500, "JavaScript": 300}) == 800


def test_empty_total_language_bytes():
    assert calculate_total_language_bytes({}) == 0


def test_primary_language():
    assert get_primary_language({"Python": 600, "JavaScript": 300}) == "Python"


def test_no_primary_language():
    assert get_primary_language({}) is None


def test_zero_byte_languages_are_excluded():
    result = calculate_language_distribution({"Python": 500, "HTML": 0})

    assert len(result) == 1
    assert result[0]["language"] == "Python"


def test_distribution_percentages_sum_to_100():
    result = calculate_language_distribution(
        {"Python": 333, "JavaScript": 333, "HTML": 334}
    )

    assert sum(item["percentage"] for item in result) == 100.0


def test_negative_language_bytes_rejected():
    with pytest.raises(ValueError):
        calculate_language_distribution({"Python": -100})
