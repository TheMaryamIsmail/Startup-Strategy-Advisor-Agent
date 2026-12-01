"""End-to-end FastAPI API tests covering analyze, approve, chat, history, RAG, and PDF."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_full_api_lifecycle(tmp_path: Path):
    kb_dir = Path(__file__).resolve().parent.parent / "knowledge_base"
    settings = Settings(
        demo_mode=True,
        google_api_key="",
        database_path=str(tmp_path / "api.db"),
        knowledge_base_dir=str(kb_dir),
        log_dir=str(tmp_path / "logs"),
    )
    app = create_app(custom_settings=settings)

    with TestClient(app) as client:
        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["mode"] == "demo"

        # 1. Analyze with Human Approval enabled
        resp = client.post(
            "/api/v1/sessions/analyze",
            json={
                "idea": "AI-powered clinical documentation assistant for dental clinics",
                "target_market": "United States",
                "initial_budget_usd": 20000,
                "require_human_approval": True,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        session_id = data["session_id"]
        assert data["status"] == "awaiting_approval"
        assert data["competitor_analysis"]["swot_analysis"]["strengths"]
        assert data["business_model"]["business_model_canvas"]["value_propositions"]

        # 2. Approve & finalize
        approve_resp = client.post(
            f"/api/v1/sessions/{session_id}/approve",
            json={"approved": True, "founder_feedback": "Focus on DSO multi-clinic groups"},
        )
        assert approve_resp.status_code == 200
        final_data = approve_resp.json()
        assert final_data["status"] == "completed"
        assert len(final_data["investor_pitch"]["pitch_deck_slides"]) == 10

        # 3. Follow-up chat
        chat_resp = client.post(
            f"/api/v1/sessions/{session_id}/chat",
            json={"message": "How should we price our tiers?"},
        )
        assert chat_resp.status_code == 200
        assert "pricing" in chat_resp.json()["assistant_message"]["content"].lower()

        # 4. Export PDF
        pdf_resp = client.get(f"/api/v1/sessions/{session_id}/export/pdf")
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content.startswith(b"%PDF")

        # 5. List & RAG search
        list_resp = client.get("/api/v1/sessions")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        rag_resp = client.get("/api/v1/rag/search?q=unit+economics")
        assert rag_resp.status_code == 200
        assert len(rag_resp.json()["results"]) >= 1
