import os
from typing import Any, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend import mentor_agent, SYSTEM_INSTRUCTIONS


class Message(BaseModel):
    sender: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[Message] = []


class ChatResponse(BaseModel):
    response: str


app = FastAPI()

origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
)


def _normalize_content(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
                else:
                    parts.append(str(item))
            else:
                parts.append(str(item))
        return "".join(parts)
    return str(content)


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    messages = [SystemMessage(content=SYSTEM_INSTRUCTIONS)]

    for item in request.history:
        sender = item.sender.strip().lower()
        if sender in {"you", "user", "human"}:
            messages.append(HumanMessage(content=item.content))
        else:
            messages.append(AIMessage(content=item.content))

    if request.message:
        messages.append(HumanMessage(content=request.message))

    result = mentor_agent.invoke({"messages": messages})
    assistant_message = result["messages"][-1]
    normalized = _normalize_content(assistant_message.content)

    return {"response": normalized}
