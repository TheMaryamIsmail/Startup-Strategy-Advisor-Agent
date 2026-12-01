"""Tests for FAISS RAG, SQLite session memory, and PDF export services."""

from pathlib import Path

from app.config import Settings
from app.services.llm import LLMService
from app.services.memory import SessionMemoryStore
from app.services.pdf_export import generate_strategy_pdf
from app.services.rag import KnowledgeBaseRAG
from app.agents.graph import StrategyWorkflowManager


def _test_settings(tmp_path: Path) -> Settings:
    kb_dir = Path(__file__).resolve().parent.parent / "knowledge_base"
    return Settings(
        demo_mode=True,
        google_api_key="",
        database_path=str(tmp_path / "test.db"),
        knowledge_base_dir=str(kb_dir),
        faiss_index_dir=str(tmp_path / "faiss"),
        log_dir=str(tmp_path / "logs"),
    )


def test_rag_retrieves_relevant_chunks(tmp_path: Path):
    settings = _test_settings(tmp_path)
    rag = KnowledgeBaseRAG(settings)
    assert len(rag.chunks) >= 5
    results = rag.retrieve("TAM SAM SOM bottom-up market sizing", top_k=2)
    assert len(results) == 2
    assert any("tam_sam_som" in str(r["source"]) for r in results)


def test_memory_and_pdf_export(tmp_path: Path):
    settings = _test_settings(tmp_path)
    memory = SessionMemoryStore(settings.database_path)
    rag = KnowledgeBaseRAG(settings)
    llm = LLMService(settings)
    workflow = StrategyWorkflowManager(llm_service=llm, rag_service=rag)

    session = memory.create_session(
        session_id="sess-pdf-1",
        idea="AI procurement copilot for boutique hospitality groups",
        target_market="North America",
        initial_budget_usd=30000,
        mode="demo",
    )
    completed = workflow.run_initial(session, require_human_approval=False)
    memory.update_session_state(completed)

    loaded = memory.get_session("sess-pdf-1")
    assert loaded is not None
    assert loaded.status == "completed"
    assert loaded.investor_pitch is not None

    pdf_bytes = generate_strategy_pdf(loaded)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2000

    # Chat history persistence
    msg1 = memory.add_chat_message("sess-pdf-1", "user", "What is our break-even?")
    msg2 = memory.add_chat_message("sess-pdf-1", "assistant", "Break-even is Month 10.")
    history = memory.get_chat_messages("sess-pdf-1")
    assert [m.id for m in history] == [msg1.id, msg2.id]
