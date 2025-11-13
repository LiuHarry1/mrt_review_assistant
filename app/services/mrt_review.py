from __future__ import annotations

import json
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence

from pydantic import BaseModel, Field

from ..config import CHECKLIST_PATH
from .llm_client import DashScopeClient, DashScopeError, get_dashscope_client


class ChecklistItem(BaseModel):
    id: str = Field(..., description="Unique identifier of the checklist item.")
    name: str = Field(..., description="Short name of the checklist item.")
    description: str = Field(..., description="Detailed checklist description.")


class ReviewIssue(BaseModel):
    checklist_id: str
    severity: str = Field(..., description="Issue severity such as high/medium/low.")
    feedback: str


class ReviewOutcome(BaseModel):
    issues: List[ReviewIssue]
    summary: Optional[str] = None
    raw_response: Optional[str] = None


@lru_cache
def load_default_checklist(path: Optional[str] = None) -> Sequence[ChecklistItem]:
    checklist_path = CHECKLIST_PATH if path is None else path
    with open(checklist_path, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    return [ChecklistItem(**item) for item in data["items"]]


def format_checklist_for_prompt(checklist: Iterable[ChecklistItem]) -> str:
    lines = []
    for item in checklist:
        lines.append(f"{item.id}: {item.name}\n- {item.description}")
    return "\n".join(lines)


def build_review_messages(
    mrt_text: str,
    checklist: Sequence[ChecklistItem],
    *,
    language: str = "Chinese",
) -> List[Dict[str, str]]:
    checklist_text = format_checklist_for_prompt(checklist)
    system_prompt = (
        "You are an expert QA engineer specialising in Manual Regression Testing (MRT). "
        "Review the provided MRT test cases using the checklist. "
        "Return your findings in strict JSON with the schema:\n"
        "{\n"
        '  "issues": [\n'
        '     {"checklist_id": "CL-01", "severity": "high|medium|low", "feedback": "actionable suggestion"}\n'
        "  ],\n"
        '  "summary": "Optional overall summary"\n'
        "}\n"
        "Only include checklist items that require improvement in the issues array. "
        "If everything is satisfactory, return an empty issues array. "
        "Respond in the MRT author's language when giving feedback."
    )
    user_prompt = (
        f"Checklist:\n{checklist_text}\n\n"
        f"MRT content:\n{mrt_text}\n\n"
        "Deliverable: JSON review as defined in the system prompt."
    )
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def parse_review_response(raw_text: str) -> ReviewOutcome:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        # Fallback when model does not respect JSON format.
        fallback_issue = ReviewIssue(
            checklist_id="N/A",
            severity="medium",
            feedback=raw_text.strip(),
        )
        return ReviewOutcome(issues=[fallback_issue], raw_response=raw_text)

    issues = [
        ReviewIssue(**issue)
        for issue in payload.get("issues", [])
        if issue.get("feedback")
    ]
    summary = payload.get("summary")
    return ReviewOutcome(issues=issues, summary=summary, raw_response=raw_text)


async def review_mrt(
    mrt_text: str,
    checklist: Optional[Sequence[ChecklistItem]] = None,
    *,
    client: Optional[DashScopeClient] = None,
) -> ReviewOutcome:
    checklist_items = (
        list(checklist) if checklist is not None else list(load_default_checklist())
    )
    if not checklist_items:
        raise ValueError("Checklist is empty; cannot perform MRT review.")

    llm_client = client if client is not None else get_dashscope_client()
    messages = build_review_messages(mrt_text, checklist_items)
    raw_response = await llm_client.generate_chat_completion(messages)
    return parse_review_response(raw_response)

