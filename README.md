# GitHub Repository Analyzer

An interactive dashboard for analyzing public GitHub repositories and discovering insights about code composition, contributors, development activity, and repository health.

## Features

- Repository overview and metadata
- Programming language distribution and statistics
- Commit history and development activity analysis
- Contributor analytics and rankings
- Issues and pull request statistics
- Repository file explorer and README preview
- Downloadable JSON analysis report
- Five CSV exports covering languages, commits, contributors, issues, and pull requests
- Optional GitHub token authentication for higher API rate limits

## Tech Stack

- Python 3.11+
- Streamlit
- Pandas
- Plotly
- GitHub REST API
- Requests
- python-dotenv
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

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -e ".[dev]"
```

## Configuration

Copy `.env.example` to `.env` and configure your GitHub token:

```env
GITHUB_TOKEN=your_github_token_here
```

A token is optional. Without authentication, GitHub applies lower API rate limits. For more reliable analysis, configure a fine-grained personal access token with read-only access to public repository metadata, contents, issues, and pull requests.

Never commit your `.env` file or share your token.

## Run the Application

```bash
streamlit run app.py
```

Enter a public GitHub repository URL to begin analyzing it.

## Reports

The dashboard provides:

- One complete JSON report
- Languages CSV
- Commits CSV
- Contributors CSV
- Issues CSV
- Pull requests CSV

Exported records are subject to the GitHub API pagination limits used by the application.

## Development

Run the test suite:

```bash
python -m pytest
```

Check code quality:

```bash
ruff check .
ruff format --check .
```

## Project Status

**Version:** 1.0.0  
**Status:** Completed

## License

MIT