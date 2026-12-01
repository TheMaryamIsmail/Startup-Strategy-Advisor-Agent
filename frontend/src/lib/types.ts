export interface IdeaValidationOutput {
  startup_name: string;
  one_liner: string;
  problem_statement: string;
  target_audience: string[];
  value_hypothesis: string;
  feasibility_score: number;
  feasibility_verdict: string;
  key_risks: string[];
  suggested_improvements: string[];
}

export interface MarketSizeTier {
  value_usd: string;
  methodology: string;
}

export interface MarketResearchOutput {
  market_trends: string[];
  tam: MarketSizeTier;
  sam: MarketSizeTier;
  som: MarketSizeTier;
  customer_needs: string[];
  market_opportunities: string[];
  rag_sources_used: string[];
}

export interface CompetitorProfile {
  name: string;
  competitor_type: "direct" | "indirect";
  description: string;
  pricing_tier: string;
  strengths: string[];
  weaknesses: string[];
}

export interface FeatureComparisonRow {
  feature: string;
  our_startup: string;
  competitors_summary: string;
}

export interface SWOTAnalysis {
  strengths: string[];
  weaknesses: string[];
  opportunities: string[];
  threats: string[];
}

export interface CompetitorAnalysisOutput {
  competitors: CompetitorProfile[];
  feature_comparison: FeatureComparisonRow[];
  differentiation_strategies: string[];
  swot_analysis: SWOTAnalysis;
}

export interface RevenueStream {
  name: string;
  description: string;
  pricing_model: string;
}

export interface PricingTier {
  tier_name: string;
  price: string;
  target_segment: string;
  included_features: string[];
}

export interface AcquisitionChannel {
  channel: string;
  strategy: string;
  expected_cac_tier: "Low" | "Medium" | "High";
}

export interface BusinessModelCanvas {
  key_partners: string[];
  key_activities: string[];
  key_resources: string[];
  value_propositions: string[];
  customer_relationships: string[];
  channels: string[];
  customer_segments: string[];
  cost_structure: string[];
  revenue_streams: string[];
}

export interface BusinessModelOutput {
  recommended_model: string;
  revenue_streams: RevenueStream[];
  pricing_tiers: PricingTier[];
  pricing_rationale: string;
  acquisition_channels: AcquisitionChannel[];
  business_model_canvas: BusinessModelCanvas;
}

export interface CostItem {
  item: string;
  amount_usd: number;
  category: string;
}

export interface RevenueForecastPoint {
  period: string;
  customers: number;
  monthly_revenue_usd: number;
  monthly_expenses_usd: number;
  net_cashflow_usd: number;
}

export interface UnitEconomics {
  estimated_cac_usd: number;
  estimated_ltv_usd: number;
  ltv_cac_ratio: number;
  gross_margin_pct: number;
}

export interface FinancialPlanningOutput {
  startup_costs: CostItem[];
  total_startup_cost_usd: number;
  monthly_expenses: CostItem[];
  total_monthly_burn_usd: number;
  revenue_forecast: RevenueForecastPoint[];
  unit_economics: UnitEconomics;
  break_even_months: number;
  break_even_customers: number;
  financial_assumptions: string[];
}

export interface GoToMarketPhase {
  phase_name: string;
  timeline: string;
  objectives: string[];
  tactics: string[];
}

export interface FundingRecommendation {
  stage: string;
  recommended_raise_usd: string;
  runway_months: number;
  use_of_funds: string[];
}

export interface PitchDeckSlide {
  slide_number: number;
  title: string;
  key_points: string[];
  speaker_note: string;
}

export interface InvestorPitchOutput {
  executive_summary: string;
  value_proposition: string;
  business_strategy: string;
  go_to_market_plan: GoToMarketPhase[];
  funding_recommendation: FundingRecommendation;
  pitch_deck_slides: PitchDeckSlide[];
}

export interface AgentStepLog {
  agent_name: string;
  status: "completed" | "failed" | "skipped";
  duration_ms: number;
  summary: string;
  error?: string | null;
}

export interface StrategySession {
  session_id: string;
  status: "running" | "awaiting_approval" | "completed" | "failed";
  idea: string;
  target_market?: string | null;
  initial_budget_usd?: number | null;
  created_at: string;
  updated_at: string;
  mode: "gemini" | "demo";
  idea_validation?: IdeaValidationOutput | null;
  market_research?: MarketResearchOutput | null;
  competitor_analysis?: CompetitorAnalysisOutput | null;
  business_model?: BusinessModelOutput | null;
  financial_planning?: FinancialPlanningOutput | null;
  investor_pitch?: InvestorPitchOutput | null;
  founder_feedback?: string | null;
  execution_logs: AgentStepLog[];
  error_message?: string | null;
}

export interface SessionSummary {
  session_id: string;
  startup_name: string;
  idea_preview: string;
  status: string;
  feasibility_score?: number | null;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: number;
  session_id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}
