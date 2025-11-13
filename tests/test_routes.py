import sys
from pathlib import Path

from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import create_app
from app.services.mrt_review import ReviewIssue, ReviewOutcome


client = TestClient(create_app())


def test_review_submit_success(monkeypatch):
    async def fake_review_mrt(mrt_text, checklist=None, client=None):
        return ReviewOutcome(
            issues=[
                ReviewIssue(
                    checklist_id="CL-01",
                    severity="high",
                    feedback="Fake issue for testing.",
                )
            ],
            summary="Summary text.",
            raw_response="{}",
        )

    monkeypatch.setattr("app.routers.review.review_mrt", fake_review_mrt)

    response = client.post("/review", data={"mrt_text": "sample MRT"})

    assert response.status_code == 200
    assert "Fake issue for testing." in response.text
    assert "Summary text." in response.text


def test_chat_respond_success(monkeypatch):
    class DummyDashScopeClient:
        async def generate_chat_completion(self, messages):
            assert messages[0]["role"] == "system"
            assert messages[-1]["content"] == "hello"
            return "Assistant reply."

    monkeypatch.setattr(
        "app.routers.chat.get_dashscope_client", lambda: DummyDashScopeClient()
    )

    payload = {"messages": [{"role": "user", "content": "hello"}]}
    response = client.post("/chat/respond", json=payload)

    assert response.status_code == 200
    assert response.json() == {"reply": "Assistant reply."}


