# GitHub Mentor

A CLI-based AI agent that helps junior developers find and understand beginner-friendly issues in real GitHub repositories using LangChain and the GitHub REST API.

## How it works

The agent accepts a GitHub repository URL, fetches open issues from the repository, and filters them for beginner-friendly signals. The user selects an issue by number, the agent explains the issue contents clearly, and the agent can also search the repository for relevant files to help the developer start fixing it.

## Features

- Smart beginner-friendly issue filtering and ranking
- Full issue explanation with context
- Relevant file discovery via GitHub Code Search
- Conversational CLI interface with history
- Automatic language detection (responds in the user's language)

## Tech Stack

| Component | Purpose |
| --- | --- |
| Python | Core application language and runtime |
| LangChain | Agent orchestration and tool integration |
| Google Gemini | LLM model backing the conversational assistant |
| GitHub REST API | Repository issue and code search access |

## Project Structure

- `agent.py` - Initializes the Gemini-backed mentor agent and defines system instructions.
- `tools.py` - Implements GitHub issue fetching, beginner-friendly filtering, issue content lookup, and file search.
- `main.py` - CLI entry point for interactive conversation with the mentor agent.
- `server.py` - FastAPI backend exposing the mentor agent via a `/chat` endpoint.
- `frontend/` - React application for a browser-based chat UI.
- `pyproject.toml` - Python package metadata and dependency declarations.
- `README.md` - Project documentation.

## Setup & Installation

```bash
git clone <repo-url>
cd github-mentor
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a `.env` file with the following variables:

```env
GITHUB_TOKEN=your_github_token
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Run the CLI:

```bash
python main.py
```

## Example Usage

```text
You: https://github.com/facebook/react
Mentor: Found beginner-friendly issues:
  1) #36461 - Add AI-powered pull request filtering
  2) #36420 - Fix docs typo in component guide
  3) #36398 - Add example for custom hook usage

→ Next step: Reply with a number (1, 2, 3...) to explore that issue.

You: 1
Mentor: Issue #36461 is about adding automated filtering for low-quality pull requests before they reach maintainers. The issue recommends using GitHub Actions or similar tools to screen AI-generated contributions.
→ Next step: Reply "files" to find the relevant code, or pick a different issue number.
```

## Environment Variables

| Variable | Description | Required |
| --- | --- | --- |
| `GITHUB_TOKEN` | GitHub personal access token for issue and code search access | Required |
| `GOOGLE_API_KEY` | Google API key used for Gemini requests | Required |
| `GEMINI_MODEL` | Gemini model name, e.g. `gemini-2.5-flash` | Required |
