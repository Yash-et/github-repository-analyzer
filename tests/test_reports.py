
import json

from src.reports.generator import (
    generate_csv_report,
    generate_json_report,
)


def test_generate_json_report():
    data = {
        "repository": "streamlit",
        "stars": 100,
    }

    result = generate_json_report(data)
    parsed = json.loads(result)

    assert parsed == data


def test_generate_json_report_handles_nested_data():
    data = {
        "repository": {
            "name": "streamlit",
            "languages": ["Python", "TypeScript"],
        }
    }

    assert json.loads(generate_json_report(data)) == data


def test_generate_csv_report():
    records = [
        {"name": "Python", "bytes": 1000},
        {"name": "JavaScript", "bytes": 500},
    ]

    result = generate_csv_report(records)

    assert "name,bytes" in result
    assert "Python,1000" in result
    assert "JavaScript,500" in result


def test_generate_csv_report_empty_records():
    assert generate_csv_report([]) == ""
