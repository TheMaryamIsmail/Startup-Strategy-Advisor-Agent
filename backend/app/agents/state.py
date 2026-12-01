"""LangGraph shared state definition for the 6-agent startup strategy workflow."""

from typing import Any, Optional, TypedDict


class StrategyAdvisorState(TypedDict, total=False):
    """Shared state passed and enriched sequentially across all 6 agents."""

    session_id: str
    idea: str
    target_market: Optional[str]
    initial_budget_usd: Optional[float]
    require_human_approval: bool
    mode: str

    # Structured outputs populated sequentially by each specialized agent
    idea_validation: dict[str, Any]
    market_research: dict[str, Any]
    competitor_analysis: dict[str, Any]
    business_model: dict[str, Any]
    financial_planning: dict[str, Any]
    investor_pitch: dict[str, Any]

    # Human-in-the-loop feedback captured before final report generation
    founder_approved: bool
    founder_feedback: Optional[str]

    # Execution observability & error tracking
    execution_logs: list[dict[str, Any]]
    status: str
    error_message: Optional[str]
