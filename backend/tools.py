import os
import requests
import urllib3
from typing import List, Dict, Any
from dotenv import load_dotenv
from langchain_core.tools import tool

# השתקת אזהרות ה-SSL בטרמינל עקב שימוש ב-verify=False
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def _resolve_api_url(repo_url: str) -> str:
    """פונקציית עזר פנימית לתרגום כתובת ה-URL ל-API"""
    return repo_url.replace("https://github.com/", "https://api.github.com/repos/").strip("/")

INCLUDE_LABEL_KEYWORDS = {"good first issue", "beginner", "easy", "starter", "help wanted"}
INCLUDE_TITLE_KEYWORDS = {"typo", "docs", "documentation", "readme", "test", "example"}
EXCLUDE_LABEL_KEYWORDS = {"breaking change", "performance", "security", "architecture"}
EXCLUDE_TITLE_KEYWORDS = {"regression", "crash", "vulnerability", "revert"}


def _label_names(issue: Dict[str, Any]) -> List[str]:
    labels = issue.get("labels", []) or []
    normalized = []
    for label in labels:
        if isinstance(label, dict):
            normalized.append(str(label.get("name", "")).lower())
        else:
            normalized.append(str(label).lower())
    return normalized


def _has_any_keyword(text: str, keywords: List[str]) -> bool:
    lower_text = text.lower()
    return any(keyword in lower_text for keyword in keywords)


def _is_beginner_issue(issue: Dict[str, Any]) -> bool:
    labels = _label_names(issue)
    title = issue.get("title", "") or ""
    comments = issue.get("comments") or 0

    if any(keyword in label for label in labels for keyword in EXCLUDE_LABEL_KEYWORDS):
        return False
    if _has_any_keyword(title, list(EXCLUDE_TITLE_KEYWORDS)):
        return False

    if comments == 0 and not _is_good_first_issue(issue):
        return False

    include_label_signal = any(keyword in label for label in labels for keyword in INCLUDE_LABEL_KEYWORDS)
    include_title_signal = _has_any_keyword(title, list(INCLUDE_TITLE_KEYWORDS))
    return include_label_signal or include_title_signal


def _is_good_first_issue(issue: Dict[str, Any]) -> bool:
    return any("good first issue" in label for label in _label_names(issue))


def _issue_summary(issue: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "number": issue.get("number"),
        "title": issue.get("title"),
        "labels": _label_names(issue),
        "comments": issue.get("comments"),
        "url": issue.get("html_url")
    }


@tool
def list_beginner_issues(repo_url: str) -> List[Dict[str, Any]]:
    """
    Fetches open issues from a GitHub repository.
    Returns beginner-friendly issues first, ranked so "good first issue" labels appear first.
    """
    api_url = _resolve_api_url(repo_url)
    # הוספת verify=False לקריאה
    response = requests.get(
        f"{api_url}/issues?state=open&sort=created", 
        headers=HEADERS, 
        verify=False
    )
    response.raise_for_status()
    
    raw_data = response.json()
    issues = [issue for issue in raw_data if "pull_request" not in issue]
    parsed_issues = [_issue_summary(issue) for issue in issues]

    filtered = [issue for issue in parsed_issues if _is_beginner_issue(issue)]
    ranked = sorted(
        filtered,
        key=lambda issue: (
            not _is_good_first_issue(issue),
            -(issue.get("comments") or 0),
            issue.get("title", "")
        )
    )

    if ranked:
        return ranked[:15]

    fallback = sorted(
        parsed_issues,
        key=lambda issue: -(issue.get("comments") or 0)
    )[:3]
    note = "No strictly beginner-friendly issues were found; showing the top 3 open issues instead."
    for issue in fallback:
        issue["note"] = note
    return fallback

@tool
def get_issue_content(repo_url: str, issue_number: int) -> Dict[str, Any]:
    """
    Retrieves the full details of a specific issue. 
    Use this to understand the requirements and the problem described.
    """
    api_url = _resolve_api_url(repo_url)
    # הוספת verify=False לקריאה
    response = requests.get(
        f"{api_url}/issues/{issue_number}", 
        headers=HEADERS, 
        verify=False
    )
    response.raise_for_status()
    
    issue = response.json()
    return {
        "title": issue.get("title"),
        "body": issue.get("body"),
        "author": issue.get("user", {}).get("login"),
        "url": issue.get("html_url")
    }

@tool
def search_relevant_files(repo_url: str, query: str) -> List[str]:
    """
    Searches the repository for files related to the issue topic (e.g., 'auth', 'database').
    Helps the developer find where to start looking in the codebase.
    """
    repo_path = repo_url.replace("https://github.com/", "").strip("/")
    search_url = f"https://api.github.com/search/code?q={query}+repo:{repo_path}"
    
    # הוספת verify=False לקריאה
    response = requests.get(search_url, headers=HEADERS, verify=False)
    
    if response.status_code != 200:
        return ["Search failed or no relevant files found."]
    
    items = response.json().get("items", [])
    return [item["path"] for item in items[:5]]