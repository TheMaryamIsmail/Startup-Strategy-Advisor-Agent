"""PDF report generator for completed startup strategy reports (fpdf2 with reportlab fallback)."""

from io import BytesIO

try:
    from fpdf import FPDF
except ImportError:  # pragma: no cover - fallback when fpdf2 is not installed
    FPDF = None  # type: ignore[assignment,misc]

from app.schemas.strategy import StrategySessionResponse


def _safe_text(text: str) -> str:
    """Normalize Unicode punctuation to Latin-1 safe characters for built-in PDF fonts."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "*",
        "\u2192": "->",
        "\u2265": ">=",
        "\u2264": "<=",
        "\u00a0": " ",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="replace").decode("latin-1")


if FPDF is not None:

    class StrategyPDF(FPDF):
        """Styled multi-page PDF layout for startup strategy reports."""

        def __init__(self, startup_name: str) -> None:
            super().__init__()
            self.startup_name = _safe_text(startup_name)
            self.set_auto_page_break(auto=True, margin=18)

        def header(self) -> None:
            if self.page_no() == 1:
                return
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(110, 118, 129)
            self.cell(0, 8, f"{self.startup_name} - AI Startup Strategy Report", align="L")
            self.cell(0, 8, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(220, 224, 230)
            self.line(10, 16, 200, 16)
            self.ln(3)

        def section_title(self, title: str) -> None:
            self.ln(4)
            self.set_font("Helvetica", "B", 13)
            self.set_text_color(24, 52, 94)
            self.cell(0, 8, _safe_text(title), new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(59, 130, 246)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(3)

        def subheading(self, title: str) -> None:
            self.ln(2)
            self.set_font("Helvetica", "B", 10.5)
            self.set_text_color(31, 41, 55)
            self.cell(0, 6, _safe_text(title), new_x="LMARGIN", new_y="NEXT")

        def body_text(self, text: str) -> None:
            self.set_font("Helvetica", "", 9.5)
            self.set_text_color(55, 65, 81)
            self.multi_cell(0, 5.2, _safe_text(text))
            self.ln(1)

        def bullet_list(self, items: list[str]) -> None:
            self.set_font("Helvetica", "", 9.5)
            self.set_text_color(55, 65, 81)
            for item in items:
                self.multi_cell(0, 5.2, _safe_text(f"  * {item}"))
            self.ln(1)


def _generate_with_reportlab(session: StrategySessionResponse) -> bytes:
    """Fallback styled PDF generator using ReportLab when fpdf2 is unavailable."""
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=LETTER, title="AI Startup Strategy Report")
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], textColor=colors.HexColor("#18345E"))
    h2_style = ParagraphStyle("H2Custom", parent=styles["Heading2"], textColor=colors.HexColor("#1D4ED8"), spaceBefore=10)
    h3_style = ParagraphStyle("H3Custom", parent=styles["Heading3"], textColor=colors.HexColor("#1F2937"), spaceBefore=6)
    body_style = styles["BodyText"]

    startup_name = session.idea_validation.startup_name if session.idea_validation else "Startup Strategy Report"
    story = [Paragraph(_safe_text(startup_name), title_style)]
    if session.idea_validation:
        story.append(Paragraph(_safe_text(session.idea_validation.one_liner), body_style))
        story.append(Spacer(1, 8))
        iv = session.idea_validation
        story.append(Paragraph("1. Startup Idea Validation", h2_style))
        story.append(Paragraph(_safe_text(f"Feasibility: {iv.feasibility_score}/100 - {iv.feasibility_verdict}"), body_style))
        story.append(Paragraph(_safe_text(iv.problem_statement), body_style))

    if session.market_research:
        mr = session.market_research
        story.append(Paragraph("2. Market Research (TAM / SAM / SOM)", h2_style))
        for label, tier in [("TAM", mr.tam), ("SAM", mr.sam), ("SOM", mr.som)]:
            story.append(Paragraph(_safe_text(f"<b>{label} ({tier.value_usd}):</b> {tier.methodology}"), body_style))

    if session.competitor_analysis:
        ca = session.competitor_analysis
        story.append(Paragraph("3. Competitor Analysis & SWOT", h2_style))
        story.append(Paragraph("SWOT Summary", h3_style))
        for k, vals in [
            ("Strengths", ca.swot_analysis.strengths),
            ("Weaknesses", ca.swot_analysis.weaknesses),
            ("Opportunities", ca.swot_analysis.opportunities),
            ("Threats", ca.swot_analysis.threats),
        ]:
            story.append(Paragraph(_safe_text(f"<b>{k}:</b> " + "; ".join(vals)), body_style))

    if session.business_model:
        bm = session.business_model
        story.append(Paragraph(f"4. Business Model ({_safe_text(bm.recommended_model)})", h2_style))
        story.append(Paragraph(_safe_text(bm.pricing_rationale), body_style))

    if session.financial_planning:
        fp = session.financial_planning
        story.append(Paragraph("5. Financial Planning & Break-Even", h2_style))
        story.append(
            Paragraph(
                _safe_text(
                    f"Startup Cost: ${fp.total_startup_cost_usd:,.0f} | Monthly Burn: ${fp.total_monthly_burn_usd:,.0f} | "
                    f"Break-Even: Month {fp.break_even_months} ({fp.break_even_customers} customers)"
                ),
                body_style,
            )
        )

    if session.investor_pitch:
        ip = session.investor_pitch
        story.append(Paragraph("6. Investor Pitch & Go-To-Market", h2_style))
        story.append(Paragraph(_safe_text(ip.executive_summary), body_style))
        for slide in ip.pitch_deck_slides:
            story.append(Paragraph(_safe_text(f"Slide {slide.slide_number}: {slide.title} - " + " | ".join(slide.key_points)), body_style))

    doc.build(story)
    return buf.getvalue()


def generate_strategy_pdf(session: StrategySessionResponse) -> bytes:
    """Render a complete multi-page PDF strategy report from a session."""
    if FPDF is None:
        return _generate_with_reportlab(session)
    startup_name = (
        session.idea_validation.startup_name
        if session.idea_validation
        else "Startup Strategy Report"
    )
    pdf = StrategyPDF(startup_name)
    pdf.add_page()

    # Cover Header Banner
    pdf.set_fill_color(17, 24, 39)
    pdf.rect(10, 10, 190, 34, style="F")
    pdf.set_xy(15, 15)
    pdf.set_font("Helvetica", "B", 17)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, _safe_text(startup_name), new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(15)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(191, 219, 254)
    one_liner = session.idea_validation.one_liner if session.idea_validation else session.idea[:120]
    pdf.multi_cell(180, 5.5, _safe_text(one_liner))

    pdf.set_xy(15, 37)
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(156, 163, 175)
    score_txt = (
        f"Feasibility Score: {session.idea_validation.feasibility_score}/100"
        if session.idea_validation
        else "Status: " + session.status
    )
    pdf.cell(0, 5, _safe_text(f"Session: {session.session_id}  |  {score_txt}  |  Mode: {session.mode.upper()}"))
    pdf.set_y(49)

    # 1. Idea Validation
    if session.idea_validation:
        iv = session.idea_validation
        pdf.section_title("1. Startup Idea Validation")
        pdf.subheading("Problem Statement")
        pdf.body_text(iv.problem_statement)
        pdf.subheading("Value Hypothesis & Feasibility Verdict")
        pdf.body_text(f"{iv.value_hypothesis}\nVerdict ({iv.feasibility_score}/100): {iv.feasibility_verdict}")
        pdf.subheading("Target Audience")
        pdf.bullet_list(iv.target_audience)
        pdf.subheading("Key Risks")
        pdf.bullet_list(iv.key_risks)
        pdf.subheading("Suggested Improvements")
        pdf.bullet_list(iv.suggested_improvements)

    # 2. Market Research
    if session.market_research:
        mr = session.market_research
        pdf.section_title("2. Market Research & Sizing (TAM / SAM / SOM)")
        pdf.subheading("Market Size Estimates")
        pdf.bullet_list(
            [
                f"TAM ({mr.tam.value_usd}): {mr.tam.methodology}",
                f"SAM ({mr.sam.value_usd}): {mr.sam.methodology}",
                f"SOM ({mr.som.value_usd}): {mr.som.methodology}",
            ]
        )
        pdf.subheading("Key Market Trends")
        pdf.bullet_list(mr.market_trends)
        pdf.subheading("Customer Needs")
        pdf.bullet_list(mr.customer_needs)
        pdf.subheading("Market Opportunities")
        pdf.bullet_list(mr.market_opportunities)

    # 3. Competitor Analysis & SWOT
    if session.competitor_analysis:
        ca = session.competitor_analysis
        pdf.section_title("3. Competitor Analysis & SWOT")
        for comp in ca.competitors:
            pdf.subheading(f"{comp.name} ({comp.competitor_type.title()} - {comp.pricing_tier})")
            pdf.body_text(comp.description)
            pdf.body_text(
                "Strengths: " + "; ".join(comp.strengths) + "\nWeaknesses: " + "; ".join(comp.weaknesses)
            )
        pdf.subheading("Differentiation Strategies")
        pdf.bullet_list(ca.differentiation_strategies)
        pdf.subheading("SWOT Analysis")
        pdf.bullet_list(
            [
                "Strengths: " + "; ".join(ca.swot_analysis.strengths),
                "Weaknesses: " + "; ".join(ca.swot_analysis.weaknesses),
                "Opportunities: " + "; ".join(ca.swot_analysis.opportunities),
                "Threats: " + "; ".join(ca.swot_analysis.threats),
            ]
        )

    # 4. Business Model & Canvas
    if session.business_model:
        bm = session.business_model
        pdf.section_title("4. Business Model & Business Model Canvas")
        pdf.subheading(f"Recommended Model: {bm.recommended_model}")
        pdf.body_text(bm.pricing_rationale)
        pdf.subheading("Pricing Tiers")
        pdf.bullet_list(
            [f"{t.tier_name} ({t.price} - {t.target_segment}): {', '.join(t.included_features)}" for t in bm.pricing_tiers]
        )
        pdf.subheading("Acquisition Channels")
        pdf.bullet_list([f"{c.channel} [CAC: {c.expected_cac_tier}]: {c.strategy}" for c in bm.acquisition_channels])
        bmc = bm.business_model_canvas
        pdf.subheading("Business Model Canvas (9 Building Blocks)")
        pdf.bullet_list(
            [
                "Value Propositions: " + "; ".join(bmc.value_propositions),
                "Customer Segments: " + "; ".join(bmc.customer_segments),
                "Channels: " + "; ".join(bmc.channels),
                "Customer Relationships: " + "; ".join(bmc.customer_relationships),
                "Revenue Streams: " + "; ".join(bmc.revenue_streams),
                "Key Activities: " + "; ".join(bmc.key_activities),
                "Key Resources: " + "; ".join(bmc.key_resources),
                "Key Partners: " + "; ".join(bmc.key_partners),
                "Cost Structure: " + "; ".join(bmc.cost_structure),
            ]
        )

    # 5. Financial Planning
    if session.financial_planning:
        fp = session.financial_planning
        pdf.section_title("5. Financial Planning & Break-Even Analysis")
        pdf.body_text(
            f"Total Initial Startup Cost: ${fp.total_startup_cost_usd:,.0f}  |  "
            f"Monthly Burn: ${fp.total_monthly_burn_usd:,.0f}  |  "
            f"Break-Even: Month {fp.break_even_months} ({fp.break_even_customers} customers)"
        )
        ue = fp.unit_economics
        pdf.body_text(
            f"Unit Economics -> CAC: ${ue.estimated_cac_usd:,.0f}, LTV: ${ue.estimated_ltv_usd:,.0f}, "
            f"LTV:CAC: {ue.ltv_cac_ratio:.1f}x, Gross Margin: {ue.gross_margin_pct:.1f}%"
        )
        pdf.subheading("Revenue & Cashflow Forecast")
        pdf.bullet_list(
            [
                f"{pt.period}: {pt.customers} customers | Rev: ${pt.monthly_revenue_usd:,.0f}/mo | "
                f"Exp: ${pt.monthly_expenses_usd:,.0f}/mo | Net: ${pt.net_cashflow_usd:,.0f}/mo"
                for pt in fp.revenue_forecast
            ]
        )
        pdf.subheading("Key Assumptions")
        pdf.bullet_list(fp.financial_assumptions)

    # 6. Investor Pitch & Go-To-Market
    if session.investor_pitch:
        ip = session.investor_pitch
        pdf.section_title("6. Investor Pitch, GTM Plan & Deck Outline")
        pdf.subheading("Executive Summary")
        pdf.body_text(ip.executive_summary)
        pdf.subheading("Value Proposition")
        pdf.body_text(ip.value_proposition)
        pdf.subheading("Business Strategy")
        pdf.body_text(ip.business_strategy)
        pdf.subheading("Go-To-Market Plan")
        for phase in ip.go_to_market_plan:
            pdf.body_text(f"{phase.phase_name} ({phase.timeline}) - Objectives: {'; '.join(phase.objectives)}")
            pdf.bullet_list(phase.tactics)
        fr = ip.funding_recommendation
        pdf.subheading(f"Funding Recommendation: {fr.stage} - {fr.recommended_raise_usd} ({fr.runway_months} mo runway)")
        pdf.bullet_list(fr.use_of_funds)
        pdf.subheading("10-Slide Investor Pitch Deck Outline")
        for slide in ip.pitch_deck_slides:
            pdf.body_text(f"Slide {slide.slide_number}: {slide.title} - " + " | ".join(slide.key_points))

    return bytes(pdf.output())
