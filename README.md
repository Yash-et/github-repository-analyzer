
# GitHub Repository Analyzer

An interactive dashboard for analyzing public GitHub repositories and
discovering insights about code composition, contributors, development
activity, and repository health.

## Features

- Repository overview and metadata
- Programming language analytics
- Commit activity analysis
- Contributor analytics
- Issues and pull request statistics
- Repository file explorer
- Downloadable analysis reports

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- GitHub REST API
- Requests
- Pytest
- Ruff

## Installation

Clone the repository:

```bash
git clone https://github.com/Yash-et/github-repository-analyzer.git
cd github-repository-analyzer
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -e ".[dev]"
```

Configure environment variables using `.env.example`.

Run the application:

```bash
streamlit run app.py
```

## Development

Run tests:

```bash
python -m pytest
```

Check code quality:

```bash
ruff check .
ruff format --check .
```

## Project Status

Version: 1.0.0 (In Development)

## License

MIT
