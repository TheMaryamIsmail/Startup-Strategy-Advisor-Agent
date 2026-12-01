"""FastAPI route definitions for multi-agent orchestration, approval, RAG, chat & PDF export."""

import json
import logging
import uuid
from typing import Iterator

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response, StreamingResponse

from app.agents.prompts import ADVISOR_CHAT_SYSTEM_PROMPT
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse, SessionSummary
from app.schemas.strategy import (
    AnalyzeIdeaRequest,
    ApproveStrategyRequest,
    StrategySessionResponse,
)
from app.services.pdf_export import generate_strategy_pdf

logger = logging.getLogger("strategy_advisor.api")

router = APIRouter(prefix="/api/v1", tags=["Strategy Advisor"])


def _get_services(request: Request):
    return request.app.state


def _build_chat_context(session: StrategySessionResponse) -> str:
    parts = [f"Startup Idea: {session.idea}"]
    if session.idea_validation:
        parts.append(f"Startup Name: {session.idea_validation.startup_name}")
        parts.append(f"Idea Validation: {session.idea_validation.model_dump_json()}")
    if session.market_research:
        parts.append(f"Market Research: {session.market_research.model_dump_json()}")
    if session.competitor_analysis:
        parts.append(f"Competitor & SWOT: {session.competitor_analysis.model_dump_json()}")
    if session.business_model:
        parts.append(f"Business Model & Canvas: {session.business_model.model_dump_json()}")
    if session.financial_planning:
        parts.append(f"Financial Planning: {session.financial_planning.model_dump_json()}")
    if session.investor_pitch:
        parts.append(f"Investor Pitch: {session.investor_pitch.model_dump_json()}")
    return "\n\n".join(parts)


@router.get("/health")
def health_check(state=Depends(_get_services)) -> dict:
    return {
        "status": "ok",
        "mode": state.llm.active_mode,
        "gemini_model": state.settings.gemini_model,
        "knowledge_base_chunks": len(state.rag.chunks),
    }


@router.post("/sessions/analyze", response_model=StrategySessionResponse)
def analyze_idea(payload: AnalyzeIdeaRequest, state=Depends(_get_services)) -> StrategySessionResponse:
    """Run the 6-agent LangGraph pipeline (pauses before Investor Pitch if approval is enabled)."""
    session_id = str(uuid.uuid4())[:12]
    session = state.memory.create_session(
        session_id=session_id,
        idea=payload.idea,
        target_market=payload.target_market,
        initial_budget_usd=payload.initial_budget_usd,
        mode=state.llm.active_mode,
    )
    try:
        updated = state.workflow.run_initial(
            session=session,
            require_human_approval=payload.require_human_approval,
        )
        return state.memory.update_session_state(updated)
    except Exception as exc:
        logger.exception("[%s] Workflow failed: %s", session_id, exc)
        session.status = "failed"
        session.error_message = str(exc)
        state.memory.update_session_state(session)
        raise HTTPException(status_code=500, detail=f"Strategy analysis failed: {exc}") from exc


@router.post("/sessions/analyze-stream")
def analyze_idea_stream(payload: AnalyzeIdeaRequest, state=Depends(_get_services)) -> StreamingResponse:
    """Stream real-time Server-Sent Events as each LangGraph agent completes."""
    session_id = str(uuid.uuid4())[:12]
    session = state.memory.create_session(
        session_id=session_id,
        idea=payload.idea,
        target_market=payload.target_market,
        initial_budget_usd=payload.initial_budget_usd,
        mode=state.llm.active_mode,
    )

    def event_stream() -> Iterator[str]:
        yield f"data: {json.dumps({'event': 'session_created', 'session': session.model_dump()})}\n\n"
        try:
            for node_name, values, interrupted in state.workflow.stream_initial(
                session=session,
                require_human_approval=payload.require_human_approval,
            ):
                updated = state.workflow.state_to_response(session, values, interrupted)
                state.memory.update_session_state(updated)
                event_type = "awaiting_approval" if interrupted else "agent_completed"
                yield f"data: {json.dumps({'event': event_type, 'node': node_name, 'session': updated.model_dump()})}\n\n"

            final_session = state.memory.get_session(session_id)
            yield f"data: {json.dumps({'event': 'stream_end', 'session': final_session.model_dump() if final_session else session.model_dump()})}\n\n"
        except Exception as exc:
            logger.exception("[%s] Streaming workflow failed: %s", session_id, exc)
            session.status = "failed"
            session.error_message = str(exc)
            state.memory.update_session_state(session)
            yield f"data: {json.dumps({'event': 'error', 'detail': str(exc), 'session': session.model_dump()})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/sessions/{session_id}/approve", response_model=StrategySessionResponse)
def approve_strategy(
    session_id: str,
    payload: ApproveStrategyRequest,
    state=Depends(_get_services),
) -> StrategySessionResponse:
    """Human-in-the-loop gate: approve intermediate findings and generate the final Investor Pitch."""
    session = state.memory.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not payload.approved and not payload.regenerate_agent:
        session.founder_feedback = payload.founder_feedback
        return state.memory.update_session_state(session)

    try:
        updated = state.workflow.resume_approval(
            session=session,
            founder_feedback=payload.founder_feedback,
            regenerate_agent=payload.regenerate_agent,
        )
        return state.memory.update_session_state(updated)
    except Exception as exc:
        logger.exception("[%s] Approval resume failed: %s", session_id, exc)
        session.status = "failed"
        session.error_message = str(exc)
        state.memory.update_session_state(session)
        raise HTTPException(status_code=500, detail=f"Failed to finalize strategy: {exc}") from exc


@router.get("/sessions", response_model=list[SessionSummary])
def list_sessions(limit: int = 50, state=Depends(_get_services)) -> list[SessionSummary]:
    return state.memory.list_sessions(limit=limit)


@router.get("/sessions/{session_id}", response_model=StrategySessionResponse)
def get_session(session_id: str, state=Depends(_get_services)) -> StrategySessionResponse:
    session = state.memory.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, state=Depends(_get_services)) -> dict:
    deleted = state.memory.delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"deleted": True, "session_id": session_id}


@router.get("/sessions/{session_id}/export/pdf")
def export_pdf(session_id: str, state=Depends(_get_services)) -> Response:
    session = state.memory.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    pdf_bytes = generate_strategy_pdf(session)
    startup_name = (
        session.idea_validation.startup_name.lower().replace(" ", "_")
        if session.idea_validation
        else session_id
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{startup_name}_strategy_report.pdf"'
        },
    )


@router.get("/sessions/{session_id}/chat", response_model=list[ChatMessage])
def get_chat_history(session_id: str, state=Depends(_get_services)) -> list[ChatMessage]:
    if not state.memory.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return state.memory.get_chat_messages(session_id)


@router.post("/sessions/{session_id}/chat", response_model=ChatResponse)
def post_chat_message(
    session_id: str,
    payload: ChatRequest,
    state=Depends(_get_services),
) -> ChatResponse:
    session = state.memory.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    history = [
        {"role": m.role, "content": m.content}
        for m in state.memory.get_chat_messages(session_id)
    ]
    user_msg = state.memory.add_chat_message(session_id, "user", payload.message)
    try:
        reply_text = state.llm.invoke_chat(
            system_prompt=ADVISOR_CHAT_SYSTEM_PROMPT,
            history=history,
            user_message=payload.message,
            strategy_context=_build_chat_context(session),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Chat generation failed: {exc}") from exc

    assistant_msg = state.memory.add_chat_message(session_id, "assistant", reply_text)
    return ChatResponse(
        session_id=session_id,
        user_message=user_msg,
        assistant_message=assistant_msg,
    )


@router.get("/rag/search")
def search_knowledge_base(q: str, top_k: int = 3, state=Depends(_get_services)) -> dict:
    """Inspect FAISS RAG retrieval over the startup knowledge base."""
    return {"query": q, "results": state.rag.retrieve(q, top_k=top_k)}
