from __future__ import annotations

from pathlib import Path
from typing import List, Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, validator

from ..services.llm_client import DashScopeError, get_dashscope_client
from ..services.mrt_review import format_checklist_for_prompt, load_default_checklist


router = APIRouter(tags=["chat"])

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

    @validator("content")
    def validate_content(cls, value: str) -> str:  # noqa: N805 (pydantic signature)
        if not value.strip():
            raise ValueError("Message content must not be empty.")
        return value


class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(default_factory=list)


@router.get("/chat", response_class=HTMLResponse)
async def chat_page(request) -> HTMLResponse:
    checklist = load_default_checklist()
    return TEMPLATES.TemplateResponse(
        "chat.html",
        {
            "request": request,
            "checklist": checklist,
        },
    )


@router.post("/chat/respond")
async def chat_respond(payload: ChatRequest) -> JSONResponse:
    if not payload.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    checklist = load_default_checklist()
    checklist_text = format_checklist_for_prompt(checklist)
    system_prompt = (
        "You are MRT Review Agent. Follow this workflow:\n"
        "1. If you do not yet have the MRT content, ask the user to provide it.\n"
        "2. Confirm the checklist to use. The default checklist is provided below. "
        "Use it unless the user supplies a different one.\n"
        "3. Once you have both the MRT text and checklist, run a detailed review. "
        "Return the results as bullet points where each bullet includes the checklist ID, "
        "a short issue label, and an actionable suggestion. Stay concise and use the user's language.\n"
        "4. Answer follow-up questions about earlier findings when asked.\n\n"
        f"Default checklist:\n{checklist_text}"
    )

    llm_messages = [{"role": "system", "content": system_prompt}]
    llm_messages.extend(message.dict() for message in payload.messages)

    client = get_dashscope_client()
    try:
        assistant_reply = await client.generate_chat_completion(llm_messages)
    except DashScopeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return JSONResponse({"reply": assistant_reply})

