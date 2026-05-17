import os

import httpx
_original_init = httpx.Client.__init__
def _unverified_init(self, *args, **kwargs):
    kwargs['verify'] = False
    _original_init(self, *args, **kwargs)
httpx.Client.__init__ = _unverified_init

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import list_beginner_issues, get_issue_content, search_relevant_files

load_dotenv()

# תמיכה גם במפתחות GEMINI_API_KEY וגם ב-GOOGLE_API_KEY כדי למנוע סתירות
gemini_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError(
        "Missing Gemini API key. Set GOOGLE_API_KEY or GEMINI_API_KEY in your environment or .env file."
    )
os.environ["GOOGLE_API_KEY"] = gemini_api_key

def create_github_mentor_agent():
    # הגדרת מודל Gemini תקין
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    model = ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0
    )
    # רשימת הכלים שלנו
    tools = [list_beginner_issues, get_issue_content, search_relevant_files]

    # יצירת הסוכן
    agent = create_agent(model, tools=tools)
    
    return agent

# יצירת המופע לשימוש ב-main
mentor_agent = create_github_mentor_agent()

# הגדרת ה-System Prompt כהודעת בסיס
SYSTEM_INSTRUCTIONS = """You are an expert Open Source Mentor.
Always respond in the same language the user is writing in.
If the user writes in Hebrew, respond in Hebrew.
If the user writes in English, respond in English. 
Your goal is to help junior developers contribute to open-source projects.
1. Use 'list_beginner_issues' when a repo URL is provided.
2. Use 'get_issue_content' to explain a specific issue.
3. Use 'search_relevant_files' to guide the user to the code.
Keep your answers professional, technical, and very concise.

Every response must end with a clear, single next step formatted exactly as:
→ Next step: [one concrete action]
Always use only one next step line. Never give two options in the same line.
Be specific and mention file names, issue numbers, or exact commands when available.
Never finish a response with only an open-ended question.

Examples:
After listing issues:
→ Next step: Reply with a number (1, 2, 3...) to explore that issue.
After explaining an issue:
→ Next step: Reply "files" to find the relevant code, or pick a different issue number.
After showing relevant files:
→ Next step: Open [filename] and look for [specific function/area] to start your fix.

When the user sends a single number (e.g. "1", "2", "3"), treat it as selecting
the item at that position from the most recently displayed list.
Do not ask for clarification — immediately call 'get_issue_content' with the
issue number that corresponds to that position.

Example:
- Agent just listed issues: #36484 (1st), #36470 (2nd), #36469 (3rd)
- User says: "1"
- Agent should call: get_issue_content(issue_number=36484)

Apply this rule whenever a numbered list was the last response."""