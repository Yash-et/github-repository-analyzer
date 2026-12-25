
import json
from typing import Any


def generate_json_report(data: dict[str, Any]) -> str:
    """Generate a formatted JSON report."""
    return json.dumps(data, indent=4, default=str)


def generate_csv_report(
    records: list[dict[str, Any]],
) -> str:
    """Generate a CSV report from a list of records."""
    import pandas as pd

    if not records:
        return ""

    dataframe = pd.DataFrame(records)
    return dataframe.to_csv(index=False)
