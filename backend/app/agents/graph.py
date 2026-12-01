"""Multi-agent workflow orchestration (LangGraph StateGraph + fallback state runner)."""

import logging
from typing import Any, Iterator, Optional

try:
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import Command, interrupt

    LANGGRAPH_AVAILABLE = True
except ImportError:  # pragma: no cover - fallback when langgraph isn't installed
    LANGGRAPH_AVAILABLE = False
    MemorySaver = None  # type: ignore[assignment,misc]

from app.agents.nodes import AgentNodes
from app.agents.state import StrategyAdvisorState
from app.schemas.strategy import (
    AgentStepLog,
    BusinessModelOutput,
    CompetitorAnalysisOutput,
    FinancialPlanningOutput,
    IdeaValidationOutput,
    InvestorPitchOutput,
    MarketResearchOutput,
    StrategySessionResponse,
)
from app.services.llm import LLMService
from app.services.rag import KnowledgeBaseRAG

logger = logging.getLogger("strategy_advisor.graph")


def _human_approval_node(state: StrategyAdvisorState) -> dict[str, Any]:
    """Pause before final Investor Pitch synthesis when human approval is enabled."""
    if state.get("founder_approved"):
        return {"next_step": "investor_pitch"}
    if not state.get("require_human_approval", True):
        return {"founder_approved": True, "next_step": "investor_pitch"}

    logger.info("[%s] Pausing at human_approval checkpoint", state.get("session_id"))
    decision = interrupt(
        {
            "session_id": state.get("session_id"),
            "message": "Review validation, market sizing, SWOT, business model, and financial plan before generating the final Investor Pitch.",
        }
    )

    feedback = decision.get("founder_feedback") if isinstance(decision, dict) else None
    regen = decision.get("regenerate_agent") if isinstance(decision, dict) else None
    next_step = regen if regen in ("business_model", "financial_planning") else "investor_pitch"
    return {
        "founder_approved": True,
        "founder_feedback": feedback,
        "next_step": next_step,
        "status": "running",
    }


def _route_after_approval(state: StrategyAdvisorState) -> str:
    step = state.get("next_step")
    if step in ("business_model", "financial_planning", "investor_pitch"):
        return step
    return "investor_pitch"


class ExtendedAdvisorState(StrategyAdvisorState, total=False):
    next_step: str


class StrategyWorkflowManager:
    """Compiles and executes the 6-agent LangGraph workflow (with built-in fallback)."""

    def __init__(self, llm_service: LLMService, rag_service: KnowledgeBaseRAG) -> None:
        self.nodes = AgentNodes(llm_service=llm_service, rag_service=rag_service)
        self.checkpointer = MemorySaver() if LANGGRAPH_AVAILABLE else {}
        self.graph = self._build_graph() if LANGGRAPH_AVAILABLE else None
        logger.info("StrategyWorkflowManager initialized (langgraph=%s)", LANGGRAPH_AVAILABLE)

    def _build_graph(self):
        builder = StateGraph(ExtendedAdvisorState)
        builder.add_node("idea_validation", self.nodes.idea_validation_node)
        builder.add_node("market_research", self.nodes.market_research_node)
        builder.add_node("competitor_analysis", self.nodes.competitor_analysis_node)
        builder.add_node("business_model", self.nodes.business_model_node)
        builder.add_node("financial_planning", self.nodes.financial_planning_node)
        builder.add_node("human_approval", _human_approval_node)
        builder.add_node("investor_pitch", self.nodes.investor_pitch_node)

        builder.add_edge(START, "idea_validation")
        builder.add_edge("idea_validation", "market_research")
        builder.add_edge("market_research", "competitor_analysis")
        builder.add_edge("competitor_analysis", "business_model")
        builder.add_edge("business_model", "financial_planning")
        builder.add_edge("financial_planning", "human_approval")
        builder.add_conditional_edges(
            "human_approval",
            _route_after_approval,
            {
                "business_model": "business_model",
                "financial_planning": "financial_planning",
                "investor_pitch": "investor_pitch",
            },
        )
        builder.add_edge("investor_pitch", END)

        return builder.compile(checkpointer=self.checkpointer)

    @staticmethod
    def _config(session_id: str) -> dict[str, Any]:
        return {"configurable": {"thread_id": session_id}}

    def state_to_response(
        self,
        session: StrategySessionResponse,
        state_values: dict[str, Any],
        interrupted: bool,
    ) -> StrategySessionResponse:
        session.mode = state_values.get("mode", session.mode)
        session.founder_feedback = state_values.get("founder_feedback", session.founder_feedback)
        raw_logs = state_values.get("execution_logs")
        if raw_logs is not None:
            session.execution_logs = [
                log if isinstance(log, AgentStepLog) else AgentStepLog.model_validate(log)
                for log in raw_logs
            ]

        schema_map = {
            "idea_validation": IdeaValidationOutput,
            "market_research": MarketResearchOutput,
            "competitor_analysis": CompetitorAnalysisOutput,
            "business_model": BusinessModelOutput,
            "financial_planning": FinancialPlanningOutput,
            "investor_pitch": InvestorPitchOutput,
        }
        for key, schema_cls in schema_map.items():
            val = state_values.get(key)
            if val is not None:
                parsed = val if isinstance(val, schema_cls) else schema_cls.model_validate(val)
                setattr(session, key, parsed)

        if state_values.get("error_message"):
            session.status = "failed"
            session.error_message = state_values["error_message"]
        elif interrupted:
            session.status = "awaiting_approval"
        elif state_values.get("investor_pitch") is not None:
            session.status = "completed"
        else:
            session.status = "running"

        return session

    def _ordered_initial_nodes(self) -> list[tuple[str, Any]]:
        return [
            ("idea_validation", self.nodes.idea_validation_node),
            ("market_research", self.nodes.market_research_node),
            ("competitor_analysis", self.nodes.competitor_analysis_node),
            ("business_model", self.nodes.business_model_node),
            ("financial_planning", self.nodes.financial_planning_node),
        ]

    def run_initial(self, session: StrategySessionResponse, require_human_approval: bool) -> StrategySessionResponse:
        initial_state: ExtendedAdvisorState = {
            "session_id": session.session_id,
            "idea": session.idea,
            "target_market": session.target_market,
            "initial_budget_usd": session.initial_budget_usd,
            "require_human_approval": require_human_approval,
            "founder_approved": False,
            "execution_logs": [],
            "mode": session.mode,
        }
        if self.graph is not None:
            config = self._config(session.session_id)
            self.graph.invoke(initial_state, config=config)
            snapshot = self.graph.get_state(config)
            return self.state_to_response(session, snapshot.values, bool(snapshot.next))

        # Fallback sequential state execution
        state = dict(initial_state)
        for _, fn in self._ordered_initial_nodes():
            state.update(fn(state))  # type: ignore[arg-type]
        if require_human_approval:
            self.checkpointer[session.session_id] = state
            return self.state_to_response(session, state, interrupted=True)
        state["founder_approved"] = True
        state.update(self.nodes.investor_pitch_node(state))  # type: ignore[arg-type]
        return self.state_to_response(session, state, interrupted=False)

    def stream_initial(
        self,
        session: StrategySessionResponse,
        require_human_approval: bool,
    ) -> Iterator[tuple[str, dict[str, Any], bool]]:
        initial_state: ExtendedAdvisorState = {
            "session_id": session.session_id,
            "idea": session.idea,
            "target_market": session.target_market,
            "initial_budget_usd": session.initial_budget_usd,
            "require_human_approval": require_human_approval,
            "founder_approved": False,
            "execution_logs": [],
            "mode": session.mode,
        }
        if self.graph is not None:
            config = self._config(session.session_id)
            for update in self.graph.stream(initial_state, config=config, stream_mode="updates"):
                snapshot = self.graph.get_state(config)
                interrupted = bool(snapshot.next) and "__interrupt__" in update
                for node_name in update.keys():
                    if node_name == "__interrupt__":
                        continue
                    yield node_name, snapshot.values, interrupted
                if "__interrupt__" in update:
                    yield "human_approval", snapshot.values, True
            return

        state = dict(initial_state)
        for node_name, fn in self._ordered_initial_nodes():
            state.update(fn(state))  # type: ignore[arg-type]
            yield node_name, state, False
        if require_human_approval:
            self.checkpointer[session.session_id] = state
            yield "human_approval", state, True
        else:
            state["founder_approved"] = True
            state.update(self.nodes.investor_pitch_node(state))  # type: ignore[arg-type]
            yield "investor_pitch", state, False

    def resume_approval(
        self,
        session: StrategySessionResponse,
        founder_feedback: Optional[str] = None,
        regenerate_agent: Optional[str] = None,
    ) -> StrategySessionResponse:
        if self.graph is not None:
            config = self._config(session.session_id)
            snapshot = self.graph.get_state(config)
            if snapshot.values:
                self.graph.invoke(
                    Command(
                        resume={
                            "approved": True,
                            "founder_feedback": founder_feedback,
                            "regenerate_agent": regenerate_agent,
                        }
                    ),
                    config=config,
                )
                final_snapshot = self.graph.get_state(config)
                return self.state_to_response(session, final_snapshot.values, interrupted=bool(final_snapshot.next))

        resume_state: ExtendedAdvisorState = {
            "session_id": session.session_id,
            "idea": session.idea,
            "target_market": session.target_market,
            "initial_budget_usd": session.initial_budget_usd,
            "require_human_approval": False,
            "founder_approved": True,
            "founder_feedback": founder_feedback,
            "mode": session.mode,
            "execution_logs": [log.model_dump() for log in session.execution_logs],
            "idea_validation": session.idea_validation.model_dump() if session.idea_validation else None,
            "market_research": session.market_research.model_dump() if session.market_research else None,
            "competitor_analysis": session.competitor_analysis.model_dump() if session.competitor_analysis else None,
            "business_model": session.business_model.model_dump() if session.business_model else None,
            "financial_planning": session.financial_planning.model_dump() if session.financial_planning else None,
        }
        if regenerate_agent == "business_model":
            resume_state.update(self.nodes.business_model_node(resume_state))
            resume_state.update(self.nodes.financial_planning_node(resume_state))
        elif regenerate_agent == "financial_planning":
            resume_state.update(self.nodes.financial_planning_node(resume_state))
        resume_state.update(self.nodes.investor_pitch_node(resume_state))
        return self.state_to_response(session, resume_state, interrupted=False)
