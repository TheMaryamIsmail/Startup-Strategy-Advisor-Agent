"""LangGraph agent node implementations with timing, logging, and error handling."""

import json
import logging
import time
from typing import Any, Callable, Type, TypeVar

from pydantic import BaseModel

from app.agents import demo_builders, prompts
from app.agents.state import StrategyAdvisorState
from app.schemas.strategy import (
    BusinessModelOutput,
    CompetitorAnalysisOutput,
    FinancialPlanningOutput,
    IdeaValidationOutput,
    InvestorPitchOutput,
    MarketResearchOutput,
)
from app.services.llm import LLMService
from app.services.rag import KnowledgeBaseRAG

logger = logging.getLogger("strategy_advisor.nodes")

T = TypeVar("T", bound=BaseModel)


class AgentNodes:
    """Encapsulates all 6 specialized agents with shared state logging and RAG."""

    def __init__(self, llm_service: LLMService, rag_service: KnowledgeBaseRAG) -> None:
        self.llm = llm_service
        self.rag = rag_service

    def _run_step(
        self,
        state: StrategyAdvisorState,
        agent_key: str,
        agent_label: str,
        schema_cls: Type[T],
        system_prompt: str,
        user_prompt: str,
        demo_factory: Callable[[], T],
        summary_fn: Callable[[T], str],
    ) -> dict[str, Any]:
        """Execute one agent node uniformly, capturing latency, logs, and errors."""
        start = time.perf_counter()
        logs = list(state.get("execution_logs") or [])
        logger.info("[%s] Starting %s", state.get("session_id"), agent_label)

        try:
            output = self.llm.invoke_structured(
                schema_cls=schema_cls,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                demo_factory=demo_factory,
            )
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            logs.append(
                {
                    "agent_name": agent_label,
                    "status": "completed",
                    "duration_ms": elapsed_ms,
                    "summary": summary_fn(output),
                    "error": None,
                }
            )
            logger.info("[%s] Completed %s in %d ms", state.get("session_id"), agent_label, elapsed_ms)
            return {
                agent_key: output.model_dump(),
                "execution_logs": logs,
                "mode": self.llm.active_mode,
            }
        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            logs.append(
                {
                    "agent_name": agent_label,
                    "status": "failed",
                    "duration_ms": elapsed_ms,
                    "summary": f"{agent_label} failed",
                    "error": str(exc),
                }
            )
            logger.error("[%s] %s failed: %s", state.get("session_id"), agent_label, exc)
            raise

    def idea_validation_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        idea = state["idea"]
        target_market = state.get("target_market")
        budget = state.get("initial_budget_usd")
        user_prompt = (
            f"Startup Idea:\n{idea}\n\n"
            f"Optional Target Market: {target_market or 'Not specified'}\n"
            f"Optional Initial Budget (USD): {budget if budget is not None else 'Not specified'}"
        )
        return self._run_step(
            state=state,
            agent_key="idea_validation",
            agent_label="Startup Idea Validation Agent",
            schema_cls=IdeaValidationOutput,
            system_prompt=prompts.IDEA_VALIDATION_PROMPT,
            user_prompt=user_prompt,
            demo_factory=lambda: demo_builders.build_demo_idea_validation(idea, target_market),
            summary_fn=lambda out: f"Validated '{out.startup_name}' with feasibility {out.feasibility_score}/100",
        )

    def market_research_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        iv = state.get("idea_validation") or {}
        query = f"{state['idea']} {state.get('target_market') or ''} TAM SAM SOM market sizing benchmarks"
        rag_hits = self.rag.retrieve(query, top_k=3)
        rag_sources = [f"{h['source']} ({h['section']})" for h in rag_hits]
        rag_context = "\n\n".join(
            f"[{h['source']} - {h['section']}]\n{h['content']}" for h in rag_hits
        )

        user_prompt = (
            f"Validated Startup Concept:\n{json.dumps(iv, indent=2)}\n\n"
            f"Target Market Preference: {state.get('target_market') or 'Global / Not restricted'}\n\n"
            f"Retrieved Knowledge Base Context:\n{rag_context}"
        )

        def _demo() -> MarketResearchOutput:
            return demo_builders.build_demo_market_research(
                iv, state.get("target_market"), rag_sources
            )

        return self._run_step(
            state=state,
            agent_key="market_research",
            agent_label="Market Research Agent",
            schema_cls=MarketResearchOutput,
            system_prompt=prompts.MARKET_RESEARCH_PROMPT,
            user_prompt=user_prompt,
            demo_factory=_demo,
            summary_fn=lambda out: f"Estimated TAM {out.tam.value_usd}, SAM {out.sam.value_usd}, SOM {out.som.value_usd}",
        )

    def competitor_analysis_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        iv = state.get("idea_validation") or {}
        mr = state.get("market_research") or {}
        user_prompt = (
            f"Startup Concept:\n{json.dumps(iv, indent=2)}\n\n"
            f"Market Research:\n{json.dumps(mr, indent=2)}"
        )
        return self._run_step(
            state=state,
            agent_key="competitor_analysis",
            agent_label="Competitor Analysis Agent",
            schema_cls=CompetitorAnalysisOutput,
            system_prompt=prompts.COMPETITOR_ANALYSIS_PROMPT,
            user_prompt=user_prompt,
            demo_factory=lambda: demo_builders.build_demo_competitor_analysis(iv),
            summary_fn=lambda out: f"Analyzed {len(out.competitors)} competitors & built 4-quadrant SWOT",
        )

    def business_model_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        iv = state.get("idea_validation") or {}
        mr = state.get("market_research") or {}
        ca = state.get("competitor_analysis") or {}
        feedback = state.get("founder_feedback")
        rag_hits = self.rag.retrieve("business model pricing tiers SaaS acquisition channels", top_k=2)
        rag_context = "\n\n".join(f"[{h['source']}]\n{h['content']}" for h in rag_hits)

        user_prompt = (
            f"Idea Validation:\n{json.dumps(iv, indent=2)}\n\n"
            f"Market Research:\n{json.dumps(mr, indent=2)}\n\n"
            f"Competitor & SWOT:\n{json.dumps(ca, indent=2)}\n\n"
            f"Knowledge Base Pricing/GTM Playbook:\n{rag_context}\n\n"
            f"Founder Feedback (if any): {feedback or 'None'}"
        )
        return self._run_step(
            state=state,
            agent_key="business_model",
            agent_label="Business Model Agent",
            schema_cls=BusinessModelOutput,
            system_prompt=prompts.BUSINESS_MODEL_PROMPT,
            user_prompt=user_prompt,
            demo_factory=lambda: demo_builders.build_demo_business_model(iv, feedback),
            summary_fn=lambda out: f"Designed '{out.recommended_model}' + 9-block Business Model Canvas",
        )

    def financial_planning_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        iv = state.get("idea_validation") or {}
        bm = state.get("business_model") or {}
        budget = state.get("initial_budget_usd")
        feedback = state.get("founder_feedback")
        rag_hits = self.rag.retrieve("financial modeling burn multiple break-even runway unit economics", top_k=2)
        rag_context = "\n\n".join(f"[{h['source']}]\n{h['content']}" for h in rag_hits)

        user_prompt = (
            f"Startup Concept:\n{json.dumps(iv, indent=2)}\n\n"
            f"Business Model & Pricing:\n{json.dumps(bm, indent=2)}\n\n"
            f"Initial Budget (USD): {budget if budget is not None else 'Not specified'}\n"
            f"Founder Feedback (if any): {feedback or 'None'}\n\n"
            f"Financial Benchmarks:\n{rag_context}"
        )
        return self._run_step(
            state=state,
            agent_key="financial_planning",
            agent_label="Financial Planning Agent",
            schema_cls=FinancialPlanningOutput,
            system_prompt=prompts.FINANCIAL_PLANNING_PROMPT,
            user_prompt=user_prompt,
            demo_factory=lambda: demo_builders.build_demo_financial_planning(budget, feedback),
            summary_fn=lambda out: (
                f"Burn ${out.total_monthly_burn_usd:,.0f}/mo | Break-even Month {out.break_even_months} "
                f"({out.break_even_customers} customers)"
            ),
        )

    def investor_pitch_node(self, state: StrategyAdvisorState) -> dict[str, Any]:
        rag_hits = self.rag.retrieve("investor pitch deck 10 slide narrative use of funds", top_k=2)
        rag_context = "\n\n".join(f"[{h['source']}]\n{h['content']}" for h in rag_hits)

        context_payload = {
            "idea_validation": state.get("idea_validation"),
            "market_research": state.get("market_research"),
            "competitor_analysis": state.get("competitor_analysis"),
            "business_model": state.get("business_model"),
            "financial_planning": state.get("financial_planning"),
            "founder_feedback": state.get("founder_feedback"),
        }
        user_prompt = (
            f"Full Upstream Strategy Context:\n{json.dumps(context_payload, indent=2)}\n\n"
            f"Pitch Playbook Reference:\n{rag_context}"
        )
        return self._run_step(
            state=state,
            agent_key="investor_pitch",
            agent_label="Investor Pitch Agent",
            schema_cls=InvestorPitchOutput,
            system_prompt=prompts.INVESTOR_PITCH_PROMPT,
            user_prompt=user_prompt,
            demo_factory=lambda: demo_builders.build_demo_investor_pitch(dict(state)),
            summary_fn=lambda out: (
                f"Generated GTM plan, {out.funding_recommendation.recommended_raise_usd} ask & "
                f"{len(out.pitch_deck_slides)}-slide pitch deck"
            ),
        )
