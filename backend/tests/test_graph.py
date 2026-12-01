"""Tests for LangGraph 6-agent workflow and human-in-the-loop approval interrupt."""

from pathlib import Path

from app.agents.graph import StrategyWorkflowManager
from app.config import Settings
from app.schemas.strategy import StrategySessionResponse
from app.services.llm import LLMService
from app.services.rag import KnowledgeBaseRAG


def test_langgraph_human_in_the_loop_and_resume(tmp_path: Path):
    kb_dir = Path(__file__).resolve().parent.parent / "knowledge_base"
    settings = Settings(
        demo_mode=True,
        google_api_key="",
        database_path=str(tmp_path / "graph.db"),
        knowledge_base_dir=str(kb_dir),
        log_dir=str(tmp_path / "logs"),
    )
    workflow = StrategyWorkflowManager(LLMService(settings), KnowledgeBaseRAG(settings))
    session = StrategySessionResponse(
        session_id="graph-hitl-1",
        status="running",
        idea="Automated ESG carbon accounting platform for mid-size manufacturers",
        target_market="Europe",
        initial_budget_usd=40000,
        created_at="2026-01-01T00:00:00Z",
        updated_at="2026-01-01T00:00:00Z",
        mode="demo",
    )

    paused = workflow.run_initial(session, require_human_approval=True)
    assert paused.status == "awaiting_approval"
    assert paused.idea_validation is not None
    assert paused.market_research is not None
    assert paused.competitor_analysis is not None
    assert paused.business_model is not None
    assert paused.financial_planning is not None
    assert paused.investor_pitch is None
    assert len(paused.execution_logs) == 5

    completed = workflow.resume_approval(
        paused,
        founder_feedback="Emphasize EU CSRD regulatory urgency in pitch.",
        regenerate_agent="business_model",
    )
    assert completed.status == "completed"
    assert completed.investor_pitch is not None
    assert "EU CSRD" in completed.investor_pitch.executive_summary
    assert len(completed.investor_pitch.pitch_deck_slides) == 10
    # 5 initial + business_model + financial_planning + investor_pitch = 8 logs
    assert len(completed.execution_logs) == 8
