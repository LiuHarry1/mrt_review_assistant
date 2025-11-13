from pathlib import Path

from typing import List, Optional

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from ..services.llm_client import DashScopeError
from ..services.mrt_review import ReviewOutcome, load_default_checklist, review_mrt


router = APIRouter(tags=["review"])

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


@router.get("/review", response_class=HTMLResponse)
async def review_form(request: Request) -> HTMLResponse:
    checklist = load_default_checklist()
    return TEMPLATES.TemplateResponse(
        "review.html",
        {
            "request": request,
            "checklist": checklist,
            "result": None,
            "errors": [],
        },
    )


@router.post("/review", response_class=HTMLResponse)
async def submit_review(
    request: Request,
    mrt_text: str = Form(...),
) -> HTMLResponse:
    checklist = load_default_checklist()
    errors: List[str] = []
    result: Optional[ReviewOutcome] = None

    if not mrt_text.strip():
        errors.append("请提供需要审查的 MRT 内容。")
    else:
        try:
            result = await review_mrt(mrt_text)
        except DashScopeError as exc:
            errors.append(f"调用 DashScope 失败：{exc}")
        except ValueError as exc:
            errors.append(str(exc))

    return TEMPLATES.TemplateResponse(
        "review.html",
        {
            "request": request,
            "checklist": checklist,
            "result": result,
            "errors": errors,
            "mrt_text": mrt_text,
        },
    )

