from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_PATH = PROJECT_ROOT / "app.py"


def test_app_loads_without_errors():
    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception


def test_app_displays_title():
    app = AppTest.from_file(str(APP_PATH)).run()

    assert any("GitHub Repository Analyzer" in title.value for title in app.title)


def test_app_displays_repository_input():
    app = AppTest.from_file(str(APP_PATH)).run()

    assert len(app.text_input) == 1
    assert app.text_input[0].label == "GitHub Repository URL"
