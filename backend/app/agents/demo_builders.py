"""Deterministic, idea-tailored demo output builders for offline mode & automated tests."""

import re
from typing import Any, Optional

from app.schemas.strategy import (
    AcquisitionChannel,
    BusinessModelCanvas,
    BusinessModelOutput,
    CompetitorAnalysisOutput,
    CompetitorProfile,
    CostItem,
    FeatureComparisonRow,
    FinancialPlanningOutput,
    FundingRecommendation,
    GoToMarketPhase,
    IdeaValidationOutput,
    InvestorPitchOutput,
    MarketResearchOutput,
    MarketSizeTier,
    PitchDeckSlide,
    PricingTier,
    RevenueForecastPoint,
    RevenueStream,
    SWOTAnalysis,
    UnitEconomics,
)


def _derive_startup_name(idea: str) -> str:
    words = [w for w in re.findall(r"[A-Za-z]+", idea) if len(w) > 3][:2]
    if not words:
        return "NovaVenture AI"
    stem = "".join(w.capitalize() for w in words)
    return f"{stem}AI" if not stem.endswith("AI") else stem


def build_demo_idea_validation(
    idea: str,
    target_market: Optional[str],
) -> IdeaValidationOutput:
    name = _derive_startup_name(idea)
    market = target_market or "SMB and mid-market digital teams"
    short_idea = idea.strip().rstrip(".")
    return IdeaValidationOutput(
        startup_name=name,
        one_liner=f"{name} helps {market} operationalize {short_idea[:95]} with automated AI workflows.",
        problem_statement=(
            f"Teams in {market} spend excessive manual effort and fragmented tooling trying to execute "
            f"on '{short_idea[:120]}', causing slow turnaround times, inconsistent quality, and high operational overhead."
        ),
        target_audience=[
            f"Primary: Operations & product leaders in {market} (10-250 employees)",
            "Secondary: Solo founders, agencies, and specialized consultants seeking 10x leverage",
            "Tertiary: Mid-market innovation teams automating repetitive analytical workflows",
        ],
        value_hypothesis=(
            f"By unifying domain context and structured AI execution into a single guided platform, {name} "
            "cuts execution time by 70% while improving decision consistency and auditability."
        ),
        feasibility_score=81,
        feasibility_verdict=(
            "High technical and market feasibility. Core capabilities can ship as a lean web MVP within 6-8 weeks "
            "using modern LLM APIs and structured workflows; primary execution risk lies in distribution and workflow retention."
        ),
        key_risks=[
            "Customer acquisition cost rising if positioning overlaps with horizontal AI assistants",
            "Cold-start trust: buyers require verifiable accuracy and explainable outputs before adopting",
            "LLM inference cost scaling faster than ARPU without tiered usage guardrails",
        ],
        suggested_improvements=[
            "Narrow the initial wedge to one high-frequency pain point with measurable ROI in week 1",
            "Embed human-in-the-loop review checkpoints and exportable artifacts for stakeholder buy-in",
            "Offer pre-built domain templates to reduce time-to-value under 5 minutes",
        ],
    )


def build_demo_market_research(
    idea_validation: dict[str, Any],
    target_market: Optional[str],
    rag_sources: list[str],
) -> MarketResearchOutput:
    market = target_market or "Global B2B SaaS & Productivity Software"
    name = idea_validation.get("startup_name", "The Startup")
    return MarketResearchOutput(
        market_trends=[
            "Rapid enterprise shift from generic chat prompts to structured, vertical multi-agent workflows",
            "Falling LLM inference cost per million tokens enabling profitable SaaS gross margins (72%+)",
            "Lean teams demanding consolidated platforms that replace 3-4 disconnected point tools",
            f"Growing budget allocation in {market} for workflow automation and decision intelligence",
        ],
        tam=MarketSizeTier(
            value_usd="$48.0B",
            methodology=f"Top-down global spend across {market} software and productivity automation (~16M organizations x $3,000/yr).",
        ),
        sam=MarketSizeTier(
            value_usd="$6.4B",
            methodology="Bottom-up serviceable segment: ~2.6M digitally mature SMB & mid-market teams in English-speaking & EU markets at $2,400 ACV.",
        ),
        som=MarketSizeTier(
            value_usd="$32.0M",
            methodology=f"Years 1-3 obtainable target assuming 0.5% SAM penetration (~13,300 paying accounts or ~4,500 mid-market teams for {name}).",
        ),
        customer_needs=[
            "Actionable, structured outputs ready for stakeholder review rather than raw chat transcripts",
            "Transparent reasoning and domain-grounded benchmarks to trust AI recommendations",
            "Predictable pricing and rapid onboarding without complex enterprise IT setup",
        ],
        market_opportunities=[
            "Underserved mid-market segment priced out of boutique consulting firms ($15K-$50K engagements)",
            "Template marketplace & API integration wedge into existing CRM/project tools",
            "Expansion from single-user productivity into collaborative team workspaces",
        ],
        rag_sources_used=rag_sources,
    )


def build_demo_competitor_analysis(idea_validation: dict[str, Any]) -> CompetitorAnalysisOutput:
    name = idea_validation.get("startup_name", "Our Startup")
    return CompetitorAnalysisOutput(
        competitors=[
            CompetitorProfile(
                name="Generic Horizontal AI Assistants (ChatGPT / Claude)",
                competitor_type="indirect",
                description="General-purpose conversational LLMs used manually via ad-hoc prompting.",
                pricing_tier="$20-$30/user/month",
                strengths=["Massive brand awareness", "Low entry price", "Flexible across tasks"],
                weaknesses=[
                    "No persistent domain workflow or shared multi-agent state",
                    "Requires heavy prompt engineering from the user",
                    "No structured PDF/canvas exports or audit trail",
                ],
            ),
            CompetitorProfile(
                name="Boutique Strategy & Ops Consultants",
                competitor_type="indirect",
                description="Human agencies and fractional advisors delivering bespoke plans manually.",
                pricing_tier="$5,000-$25,000 per engagement",
                strengths=["High-touch human judgment", "Executive-ready deliverables"],
                weaknesses=["Slow 4-8 week turnaround", "Prohibitively expensive for early teams"],
            ),
            CompetitorProfile(
                name="Legacy Point Workflow Tools",
                competitor_type="direct",
                description="Static template SaaS platforms with minimal AI automation.",
                pricing_tier="$49-$199/month",
                strengths=["Established SEO presence", "Predictable UI"],
                weaknesses=[
                    "Manual data entry required",
                    "Siloed modules without cross-stage reasoning or RAG grounding",
                ],
            ),
        ],
        feature_comparison=[
            FeatureComparisonRow(
                feature="End-to-End Multi-Agent Orchestration",
                our_startup="Native 6-stage collaborative pipeline",
                competitors_summary="Manual single-turn prompts or static forms",
            ),
            FeatureComparisonRow(
                feature="Domain RAG Knowledge Grounding",
                our_startup="Built-in vector retrieval over benchmarks",
                competitors_summary="None unless manually uploaded per session",
            ),
            FeatureComparisonRow(
                feature="Human-in-the-Loop Approval Gates",
                our_startup="Interactive checkpoint before final synthesis",
                competitors_summary="Not supported in automated tools",
            ),
            FeatureComparisonRow(
                feature="Exportable Executive PDF & Canvas",
                our_startup="One-click investor-ready PDF + interactive grids",
                competitors_summary="Copy-paste markdown or expensive manual slides",
            ),
        ],
        differentiation_strategies=[
            f"Position {name} as an autonomous collaborative team rather than a generic chatbot",
            "Build proprietary workflow memory and benchmark RAG datasets that compound accuracy over time",
            "Deliver instant board-ready artifacts (PDF, Canvas, Financial Model) in under 2 minutes",
        ],
        swot_analysis=SWOTAnalysis(
            strengths=[
                "Purpose-built multi-agent architecture with strict schema validation",
                "Dramatically lower cost and faster turnaround than human consultants",
                "Human-in-the-loop checkpoints build user trust and output relevance",
            ],
            weaknesses=[
                "Early brand awareness compared to incumbent horizontal AI platforms",
                "Reliance on foundational LLM API pricing and rate limits",
            ],
            opportunities=[
                "Rising demand from lean startups and SMB teams for AI-native operating systems",
                "B2B2C partnerships with accelerators, incubators, and consulting agencies",
            ],
            threats=[
                "Big tech platforms adding vertical workflow templates natively",
                "Low switching costs unless team history and integrations create lock-in",
            ],
        ),
    )


def build_demo_business_model(
    idea_validation: dict[str, Any],
    founder_feedback: Optional[str] = None,
) -> BusinessModelOutput:
    name = idea_validation.get("startup_name", "Our Startup")
    rationale = (
        "A Product-Led Growth (PLG) tiered SaaS subscription paired with usage credits keeps initial adoption "
        "frictionless while capturing higher ACV from teams and agencies."
    )
    if founder_feedback:
        rationale += f" Refined per founder feedback: {founder_feedback[:180]}"

    return BusinessModelOutput(
        recommended_model="Hybrid PLG SaaS + Team Seat & Usage Expansion",
        revenue_streams=[
            RevenueStream(
                name="Core SaaS Subscriptions",
                description="Monthly/annual recurring plans gated by active workspaces and monthly workflow runs.",
                pricing_model="Tiered recurring subscription",
            ),
            RevenueStream(
                name="Usage & Add-On Credit Packs",
                description="Additional deep-research runs, custom RAG knowledge uploads, and white-label PDF exports.",
                pricing_model="Metered consumption",
            ),
            RevenueStream(
                name="Partner & Accelerator Licensing",
                description="Bulk seat licensing for startup accelerators, agencies, and enterprise innovation labs.",
                pricing_model="Annual B2B contract",
            ),
        ],
        pricing_tiers=[
            PricingTier(
                tier_name="Starter",
                price="$29 / month",
                target_segment="Solo founders & early explorers",
                included_features=["5 full strategy runs/mo", "SWOT & Canvas views", "PDF export"],
            ),
            PricingTier(
                tier_name="Growth Pro",
                price="$79 / month",
                target_segment="Active startups & product teams",
                included_features=[
                    "25 strategy runs/mo",
                    "Custom RAG knowledge upload",
                    "Interactive advisor chat",
                    "3 team seats",
                ],
            ),
            PricingTier(
                tier_name="Scale / Agency",
                price="$249 / month",
                target_segment="Agencies, accelerators & mid-market",
                included_features=[
                    "Unlimited runs (fair use)",
                    "White-label PDF reports",
                    "API access & 10 seats",
                ],
            ),
        ],
        pricing_rationale=rationale,
        acquisition_channels=[
            AcquisitionChannel(
                channel="Founder-Led Outbound & Design Partners",
                strategy="Targeted LinkedIn outreach and live demos to first 25 ideal customer profiles.",
                expected_cac_tier="Low",
            ),
            AcquisitionChannel(
                channel="Programmatic SEO & Free Micro-Tools",
                strategy="Free interactive calculators (TAM estimator, break-even tool) converting into full runs.",
                expected_cac_tier="Low",
            ),
            AcquisitionChannel(
                channel="Accelerator & Ecosystem Partnerships",
                strategy="Co-branded perks for incubators, VC portfolios, and startup communities.",
                expected_cac_tier="Medium",
            ),
        ],
        business_model_canvas=BusinessModelCanvas(
            key_partners=[
                "Cloud & LLM API providers (Google Gemini)",
                "Startup accelerators & university incubators",
                "Fractional CFO / strategy consultants",
            ],
            key_activities=[
                "Multi-agent prompt & workflow optimization",
                "Benchmark knowledge base curation",
                "Customer onboarding & retention loops",
            ],
            key_resources=[
                "LangGraph orchestration engine",
                "Curated RAG vector database",
                "Proprietary session analytics & templates",
            ],
            value_propositions=[
                f"{name}: consultant-grade strategy in minutes instead of weeks",
                "Structured, auditable outputs with interactive human-in-the-loop control",
                "Instant investor-ready PDF & financial projections",
            ],
            customer_relationships=[
                "Self-serve guided onboarding",
                "Interactive AI co-pilot chat",
                "High-touch success for Scale/Agency tier",
            ],
            channels=[
                "Organic search & micro-tools",
                "Product Hunt / community launches",
                "B2B partner referrals",
            ],
            customer_segments=[
                "Pre-seed & Seed founders",
                "SMB product & strategy leads",
                "Startup studios & advisors",
            ],
            cost_structure=[
                "LLM token & embedding inference (COGS)",
                "Cloud hosting, database, & vector storage",
                "Product engineering & GTM acquisition spend",
            ],
            revenue_streams=[
                "Monthly & annual SaaS tiers ($29-$249/mo)",
                "Enterprise/Accelerator bulk licenses",
                "Overage usage packs",
            ],
        ),
    )


def build_demo_financial_planning(
    initial_budget_usd: Optional[float],
    founder_feedback: Optional[str] = None,
) -> FinancialPlanningOutput:
    budget = initial_budget_usd if initial_budget_usd and initial_budget_usd > 0 else 25000.0
    arpu = 79.0
    startup_costs = [
        CostItem(item="MVP Engineering & Cloud Infrastructure Setup", amount_usd=3500, category="Product"),
        CostItem(item="Legal Incorporation, IP & Privacy Compliance", amount_usd=2000, category="Legal"),
        CostItem(item="Brand Design, Landing Page & UI Assets", amount_usd=1500, category="Design"),
        CostItem(item="Initial GTM & Paid Acquisition Experiments", amount_usd=2500, category="Marketing"),
    ]
    total_startup = sum(c.amount_usd for c in startup_costs)

    monthly_expenses = [
        CostItem(item="Cloud Hosting, DB & Vector Store", amount_usd=450, category="COGS"),
        CostItem(item="Gemini LLM & Embedding Inference", amount_usd=650, category="COGS"),
        CostItem(item="Part-Time Engineering & Product Support", amount_usd=4500, category="R&D"),
        CostItem(item="Content, SEO & Outbound GTM Tools", amount_usd=1800, category="S&M"),
        CostItem(item="Accounting, Legal & SaaS Ops", amount_usd=600, category="G&A"),
    ]
    base_burn = sum(c.amount_usd for c in monthly_expenses)

    forecast_points = [
        ("Month 3", 25),
        ("Month 6", 75),
        ("Month 12", 190),
        ("Month 18", 360),
        ("Month 24", 620),
        ("Month 36", 1250),
    ]
    forecast: list[RevenueForecastPoint] = []
    for period, customers in forecast_points:
        rev = round(customers * arpu, 2)
        variable_cogs = round(customers * 7.5, 2)
        scale_ops = 0.0 if customers < 200 else (2500.0 if customers < 700 else 8000.0)
        exp = round(base_burn + variable_cogs + scale_ops, 2)
        forecast.append(
            RevenueForecastPoint(
                period=period,
                customers=customers,
                monthly_revenue_usd=rev,
                monthly_expenses_usd=exp,
                net_cashflow_usd=round(rev - exp, 2),
            )
        )

    gross_margin_pct = 82.0
    contribution_per_customer = arpu * (gross_margin_pct / 100.0)
    break_even_customers = int(round(base_burn / contribution_per_customer)) + 1

    assumptions = [
        f"Blended ARPU modeled at ${arpu:.0f}/mo (anchored on Growth Pro tier)",
        f"Modeled against starting capital reference of ${budget:,.0f}; remaining cash provides initial GTM buffer",
        "Gross margin of 82% reflects prompt caching and efficient Gemini Flash routing",
        "Monthly churn assumed at 3.5% initially, improving to 2.2% by Month 18",
    ]
    if founder_feedback:
        assumptions.append(f"Founder adjustment considered: {founder_feedback[:160]}")

    return FinancialPlanningOutput(
        startup_costs=startup_costs,
        total_startup_cost_usd=total_startup,
        monthly_expenses=monthly_expenses,
        total_monthly_burn_usd=base_burn,
        revenue_forecast=forecast,
        unit_economics=UnitEconomics(
            estimated_cac_usd=165.0,
            estimated_ltv_usd=1420.0,
            ltv_cac_ratio=8.6,
            gross_margin_pct=gross_margin_pct,
        ),
        break_even_months=10,
        break_even_customers=break_even_customers,
        financial_assumptions=assumptions,
    )


def build_demo_investor_pitch(
    state: dict[str, Any],
) -> InvestorPitchOutput:
    iv = state.get("idea_validation") or {}
    mr = state.get("market_research") or {}
    bm = state.get("business_model") or {}
    fp = state.get("financial_planning") or {}
    feedback = state.get("founder_feedback")

    name = iv.get("startup_name", "Startup")
    one_liner = iv.get("one_liner", "AI-native strategy execution platform.")
    tam_val = (mr.get("tam") or {}).get("value_usd", "$48.0B")
    sam_val = (mr.get("sam") or {}).get("value_usd", "$6.4B")
    som_val = (mr.get("som") or {}).get("value_usd", "$32.0M")
    model_name = bm.get("recommended_model", "Hybrid PLG SaaS")
    be_months = fp.get("break_even_months", 10)
    be_cust = fp.get("break_even_customers", 125)

    exec_summary = (
        f"{name} is transforming how teams execute with a collaborative multi-agent platform: {one_liner} "
        f"Addressing a {tam_val} global TAM ({sam_val} SAM), {name} replaces fragmented manual workflows with "
        f"structured, human-verified AI execution. With a {model_name} monetization engine, the business reaches "
        f"operating break-even in Month {be_months} at {be_cust} paying customers."
    )
    if feedback:
        exec_summary += f" Strategic founder priority incorporated: {feedback}"

    return InvestorPitchOutput(
        executive_summary=exec_summary,
        value_proposition=iv.get(
            "value_hypothesis",
            f"{name} delivers 10x faster execution and consultant-grade outputs at software margins.",
        ),
        business_strategy=(
            "Phase 1 establishes a wedge via high-intent workflow automation and interactive artifact exports. "
            "Phase 2 compounds defensibility through proprietary RAG benchmarks, team collaboration seats, and "
            "ecosystem integrations before expanding into enterprise/partner licensing in Phase 3."
        ),
        go_to_market_plan=[
            GoToMarketPhase(
                phase_name="Phase 1: Launch & Design Partners",
                timeline="Months 1-3",
                objectives=["Validate core workflow retention with 25 design partners", "Reach $2K MRR"],
                tactics=[
                    "Founder-led LinkedIn outbound and customer discovery interviews",
                    "Product Hunt & indie hacker launch with free interactive micro-tool",
                    "Weekly iteration on onboarding time-to-value (< 5 mins)",
                ],
            ),
            GoToMarketPhase(
                phase_name="Phase 2: Repeatable PLG Growth",
                timeline="Months 4-12",
                objectives=["Scale to 190+ paying customers ($15K MRR)", "Hit break-even trajectory"],
                tactics=[
                    "Programmatic SEO comparison pages and downloadable strategy templates",
                    "Co-marketing webinars with startup accelerators and niche newsletters",
                    "In-product team sharing & PDF export referral loops",
                ],
            ),
            GoToMarketPhase(
                phase_name="Phase 3: Scale & Partner Channel",
                timeline="Months 13-24",
                objectives=["Cross $50K MRR (~$600K ARR)", "Launch Agency/Accelerator multi-seat tier"],
                tactics=[
                    "Dedicated partner channel for incubators and consulting firms",
                    "CRM/Slack/Notion native integrations for sticky daily usage",
                    "Targeted paid search on high-intent commercial keywords",
                ],
            ),
        ],
        funding_recommendation=FundingRecommendation(
            stage="Pre-Seed",
            recommended_raise_usd="$350,000",
            runway_months=18,
            use_of_funds=[
                "50% ($175K) - Product & AI Engineering (multi-agent reliability, integrations, RAG pipeline)",
                "30% ($105K) - Go-To-Market & Growth (SEO, partner channel, outbound experimentation)",
                "20% ($70K) - Operations, Cloud/LLM Infrastructure & Legal Reserve",
            ],
        ),
        pitch_deck_slides=[
            PitchDeckSlide(
                slide_number=1,
                title=f"{name} - Vision & One-Liner",
                key_points=[one_liner, "Pre-Seed Raise: $350K for 18-month runway"],
                speaker_note="Open with a sharp 15-second hook framing the category shift.",
            ),
            PitchDeckSlide(
                slide_number=2,
                title="The Problem",
                key_points=[
                    iv.get("problem_statement", "Fragmented manual execution slows teams down."),
                    "Existing alternatives are either too generic or cost $15K+ via consultants.",
                ],
                speaker_note="Ground the problem in a real customer story showing wasted hours and cost.",
            ),
            PitchDeckSlide(
                slide_number=3,
                title="The Solution",
                key_points=[
                    "6 specialized AI agents collaborating over shared state",
                    "Human-in-the-loop approval + one-click board-ready exports",
                ],
                speaker_note="Show a 60-second product walkthrough highlighting structured output quality.",
            ),
            PitchDeckSlide(
                slide_number=4,
                title="Why Now & Market Opportunity",
                key_points=[f"TAM: {tam_val}", f"SAM: {sam_val}", f"3-Year SOM Target: {som_val}"],
                speaker_note="Walk through the bottom-up customer math so SAM and SOM feel concrete.",
            ),
            PitchDeckSlide(
                slide_number=5,
                title="Validation & Early Signals",
                key_points=[
                    f"Feasibility Score: {iv.get('feasibility_score', 81)}/100",
                    "Clear primary & secondary ICP segments identified",
                ],
                speaker_note="Highlight early customer discovery insights and design partner interest.",
            ),
            PitchDeckSlide(
                slide_number=6,
                title="Business Model & Pricing",
                key_points=[
                    f"Model: {model_name}",
                    "3 Tiers ($29 / $79 / $249 per month) + usage & partner licensing",
                ],
                speaker_note="Explain why $79/mo Growth Pro anchors high LTV:CAC unit economics.",
            ),
            PitchDeckSlide(
                slide_number=7,
                title="Go-To-Market Engine",
                key_points=[
                    "Founder-led outbound -> Programmatic SEO -> Accelerator partnerships",
                    "Low-CAC micro-tool funnel driving self-serve trials",
                ],
                speaker_note="Emphasize capital-efficient distribution before paid ad scaling.",
            ),
            PitchDeckSlide(
                slide_number=8,
                title="Competitive Landscape & Moat",
                key_points=[
                    "Beats generic chatbots via multi-agent state & RAG grounding",
                    "Beats agencies on speed (minutes vs weeks) and 100x lower cost",
                ],
                speaker_note="Walk through the feature comparison matrix and SWOT strengths.",
            ),
            PitchDeckSlide(
                slide_number=9,
                title="Financial Projections & Unit Economics",
                key_points=[
                    f"Break-even in Month {be_months} ({be_cust} customers)",
                    "82% Gross Margin | > 8x LTV:CAC potential",
                ],
                speaker_note="Point out disciplined monthly burn and clear milestone progression.",
            ),
            PitchDeckSlide(
                slide_number=10,
                title="The Ask & 18-Month Milestones",
                key_points=[
                    "Raising $350K Pre-Seed (18 months runway)",
                    "Target: 360+ paying customers & $28K+ MRR by Month 18",
                ],
                speaker_note="Close confidently with how this capital unlocks Series/Seed readiness.",
            ),
        ],
    )
