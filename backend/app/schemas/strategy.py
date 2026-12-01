"""Pydantic schemas for structured multi-agent outputs and API payloads."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


# --- 1. Idea Validation Agent ---
class IdeaValidationOutput(BaseModel):
    startup_name: str = Field(..., description="Concise proposed name or working title")
    one_liner: str = Field(..., description="Single-sentence pitch summary")
    problem_statement: str = Field(..., description="Clear articulation of the core problem")
    target_audience: list[str] = Field(..., description="Primary and secondary target customer segments")
    value_hypothesis: str = Field(..., description="Core value delivered to the user")
    feasibility_score: int = Field(..., ge=1, le=100, description="Feasibility score from 1 to 100")
    feasibility_verdict: str = Field(..., description="Assessment of technical, market, and execution feasibility")
    key_risks: list[str] = Field(..., description="Top startup risks to validate early")
    suggested_improvements: list[str] = Field(..., description="Actionable refinements to strengthen the idea")


# --- 2. Market Research Agent ---
class MarketSizeTier(BaseModel):
    value_usd: str = Field(..., description="Estimated dollar size (e.g., '$42B')")
    methodology: str = Field(..., description="Bottom-up or top-down calculation assumptions")


class MarketResearchOutput(BaseModel):
    market_trends: list[str] = Field(..., description="Macro and industry trends supporting timing")
    tam: MarketSizeTier = Field(..., description="Total Addressable Market")
    sam: MarketSizeTier = Field(..., description="Serviceable Addressable Market")
    som: MarketSizeTier = Field(..., description="Serviceable Obtainable Market (Years 1-3)")
    customer_needs: list[str] = Field(..., description="Unmet or underserved customer pain points")
    market_opportunities: list[str] = Field(..., description="High-leverage market gaps and expansion paths")
    rag_sources_used: list[str] = Field(default_factory=list, description="Knowledge base sources referenced")


# --- 3. Competitor Analysis Agent (+ SWOT) ---
class CompetitorProfile(BaseModel):
    name: str
    competitor_type: Literal["direct", "indirect"]
    description: str
    pricing_tier: str
    strengths: list[str]
    weaknesses: list[str]


class FeatureComparisonRow(BaseModel):
    feature: str
    our_startup: str
    competitors_summary: str


class SWOTAnalysis(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    opportunities: list[str]
    threats: list[str]


class CompetitorAnalysisOutput(BaseModel):
    competitors: list[CompetitorProfile]
    feature_comparison: list[FeatureComparisonRow]
    differentiation_strategies: list[str]
    swot_analysis: SWOTAnalysis


# --- 4. Business Model Agent (+ Business Model Canvas) ---
class RevenueStream(BaseModel):
    name: str
    description: str
    pricing_model: str


class PricingTier(BaseModel):
    tier_name: str
    price: str
    target_segment: str
    included_features: list[str]


class AcquisitionChannel(BaseModel):
    channel: str
    strategy: str
    expected_cac_tier: Literal["Low", "Medium", "High"]


class BusinessModelCanvas(BaseModel):
    key_partners: list[str]
    key_activities: list[str]
    key_resources: list[str]
    value_propositions: list[str]
    customer_relationships: list[str]
    channels: list[str]
    customer_segments: list[str]
    cost_structure: list[str]
    revenue_streams: list[str]


class BusinessModelOutput(BaseModel):
    recommended_model: str
    revenue_streams: list[RevenueStream]
    pricing_tiers: list[PricingTier]
    pricing_rationale: str
    acquisition_channels: list[AcquisitionChannel]
    business_model_canvas: BusinessModelCanvas


# --- 5. Financial Planning Agent ---
class CostItem(BaseModel):
    item: str
    amount_usd: float
    category: str


class RevenueForecastPoint(BaseModel):
    period: str = Field(..., description="e.g., 'Month 3', 'Month 6', 'Month 12', 'Month 24', 'Month 36'")
    customers: int
    monthly_revenue_usd: float
    monthly_expenses_usd: float
    net_cashflow_usd: float


class UnitEconomics(BaseModel):
    estimated_cac_usd: float
    estimated_ltv_usd: float
    ltv_cac_ratio: float
    gross_margin_pct: float


class FinancialPlanningOutput(BaseModel):
    startup_costs: list[CostItem]
    total_startup_cost_usd: float
    monthly_expenses: list[CostItem]
    total_monthly_burn_usd: float
    revenue_forecast: list[RevenueForecastPoint]
    unit_economics: UnitEconomics
    break_even_months: int
    break_even_customers: int
    financial_assumptions: list[str]


# --- 6. Investor Pitch Agent ---
class GoToMarketPhase(BaseModel):
    phase_name: str
    timeline: str
    objectives: list[str]
    tactics: list[str]


class FundingRecommendation(BaseModel):
    stage: str
    recommended_raise_usd: str
    runway_months: int
    use_of_funds: list[str]


class PitchDeckSlide(BaseModel):
    slide_number: int
    title: str
    key_points: list[str]
    speaker_note: str


class InvestorPitchOutput(BaseModel):
    executive_summary: str
    value_proposition: str
    business_strategy: str
    go_to_market_plan: list[GoToMarketPhase]
    funding_recommendation: FundingRecommendation
    pitch_deck_slides: list[PitchDeckSlide]


# --- Execution Trace & API Contracts ---
class AgentStepLog(BaseModel):
    agent_name: str
    status: Literal["completed", "failed", "skipped"]
    duration_ms: int
    summary: str
    error: Optional[str] = None


class AnalyzeIdeaRequest(BaseModel):
    idea: str = Field(..., min_length=10, max_length=4000, description="Startup idea description")
    target_market: Optional[str] = Field(None, max_length=500, description="Optional target geography or industry")
    initial_budget_usd: Optional[float] = Field(None, ge=0, description="Optional starting capital in USD")
    require_human_approval: bool = Field(
        default=True,
        description="Pause before Investor Pitch Agent so founder can review & approve intermediate findings",
    )


class ApproveStrategyRequest(BaseModel):
    approved: bool = Field(default=True, description="Whether to proceed to final Investor Pitch generation")
    founder_feedback: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Optional adjustments or focus notes for the Investor Pitch Agent",
    )
    regenerate_agent: Optional[Literal["business_model", "financial_planning"]] = Field(
        default=None,
        description="Optional upstream agent to re-run with founder feedback before final report",
    )


class StrategySessionResponse(BaseModel):
    session_id: str
    status: Literal["running", "awaiting_approval", "completed", "failed"]
    idea: str
    target_market: Optional[str] = None
    initial_budget_usd: Optional[float] = None
    created_at: str
    updated_at: str
    mode: Literal["gemini", "demo"] = "gemini"
    idea_validation: Optional[IdeaValidationOutput] = None
    market_research: Optional[MarketResearchOutput] = None
    competitor_analysis: Optional[CompetitorAnalysisOutput] = None
    business_model: Optional[BusinessModelOutput] = None
    financial_planning: Optional[FinancialPlanningOutput] = None
    investor_pitch: Optional[InvestorPitchOutput] = None
    founder_feedback: Optional[str] = None
    execution_logs: list[AgentStepLog] = Field(default_factory=list)
    error_message: Optional[str] = None
