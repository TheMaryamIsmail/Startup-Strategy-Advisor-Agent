---
marp: true
theme: default
paginate: true
---

# Slide 1: AI Startup Strategy Advisor
**Transforming Raw Ideas Into Investor-Ready Strategies via Multi-Agent AI**
- Capstone Portfolio Project (Industry-Level)
- Stack: LangGraph · Google Gemini · FastAPI · FAISS RAG · Next.js · SQLite

---

# Slide 2: The Problem Founders Face
- Early-stage founders lack resources ($10K–$50K) to hire market analysts, fractional CFOs, and pitch consultants.
- Generic single-prompt chatbots produce unstructured, generic text with no cross-stage consistency.
- Strategy requires **sequential, interconnected reasoning** across validation, market sizing, competition, pricing, and financials.

---

# Slide 3: Our Solution
- A **6-Agent Collaborative Strategy Studio** orchestrated via LangGraph.
- Every agent reads and enriches a typed **Shared State (`StrategyAdvisorState`)**.
- **Human-in-the-Loop** approval gate lets the founder steer strategy before final pitch synthesis.
- One-click **Investor PDF Export**, **SWOT Matrix**, **9-Block Business Model Canvas**, and **Advisor Co-Pilot Chat**.

---

# Slide 4: Multi-Agent Architecture (LangGraph)
1. **Idea Validation Agent** → Problem, ICP, Feasibility Score (1–100), Risks
2. **Market Research Agent** → Trends, Bottom-up TAM/SAM/SOM + **FAISS RAG**
3. **Competitor Analysis Agent** → Direct/Indirect Rivals, Matrix & **SWOT**
4. **Business Model Agent** → Monetization, 3 Pricing Tiers & **9-Block Canvas**
5. **Financial Planning Agent** → Burn, 36-Month Forecast, Unit Economics, Break-Even
6. **Human Approval Gate (`interrupt`)** → Founder Feedback / Optional Regeneration
7. **Investor Pitch Agent** → Executive Summary, 3-Phase GTM, Funding Ask, 10-Slide Deck

---

# Slide 5: Enterprise Engineering Highlights
- **Strict Pydantic v2 Structured Outputs**: Zero brittle regex parsing of LLM text.
- **FAISS Retrieval-Augmented Generation**: Grounds market & financial estimates in SaaS/VC playbooks.
- **Real-Time SSE Streaming**: Live pipeline stepper updates as each node finishes.
- **SQLite Persistence**: Full session history & grounded follow-up chat memory.
- **Error Handling & Audit Logging**: Per-agent latency tracking (`duration_ms`) and graceful fallback.

---

# Slide 6: Interactive Frontend Experience (Next.js)
- **Session History Sidebar**: Revisit, compare, or delete past startup analyses.
- **Live LangGraph Pipeline Tracker**: Visualizes agent execution & approval pause in real time.
- **Executive Tabs**: Validation, Market & Competitors, SWOT & Canvas Grid, Revenue vs. Burn Charts, 10-Slide Deck Viewer, and Advisor Chat.

---

# Slide 7: Financial Modeling & Unit Economics
- Itemized MVP startup costs and monthly operating burn (COGS, R&D, S&M, G&A).
- 36-month milestone projections (Month 3 → Month 36) tracking customer growth & net cashflow.
- Automated calculation of **CAC, LTV, LTV:CAC Ratio, Gross Margin %, and Break-Even Month**.

---

# Slide 8: Human-in-the-Loop Control
- Built natively using LangGraph `interrupt()` and `MemorySaver` checkpoints.
- Founders inspect Agents 1–5 before committing to the final pitch narrative.
- Supports injecting custom priorities (e.g., *"Focus on EU CSRD enterprise buyers"*) and selectively re-running upstream Business Model or Financial Planning nodes.

---

# Slide 9: Live Demo Walkthrough
1. Enter startup idea + target market + budget (or select a sample preset).
2. Watch Agents 1–5 stream live completion in the pipeline tracker.
3. Review SWOT, 9-Block Canvas, and Financial Charts at the Approval Gate.
4. Provide founder feedback → Approve → Inspect 10-Slide Deck & Export PDF.
5. Ask follow-up questions in the **Advisor Chat** tab.

---

# Slide 10: Cloud Deployment & Future Roadmap
- **Deployment Ready**: Backend Dockerized (`render.yaml` for Render); Frontend configured for Vercel (`vercel.json`).
- **Next Milestones**:
  - Live web search tool integration for real-time competitor pricing scraping.
  - Multi-user workspace authentication & team collaboration.
  - Direct `.pptx` PowerPoint deck export alongside PDF reports.
