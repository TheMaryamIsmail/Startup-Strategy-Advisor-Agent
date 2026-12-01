# AI Startup Strategy Advisor (Multi-Agent AI System)

An enterprise-grade **6-agent LangGraph + Google Gemini** strategy studio built with **FastAPI**, **Next.js (TypeScript + Tailwind CSS)**, **FAISS RAG**, **SQLite persistence**, **Human-in-the-Loop approval**, and **PDF export**.

---

## Key Features

### 6 Specialized Collaborative AI Agents (LangGraph)
1. **Startup Idea Validation Agent** — Evaluates problem statement, target audience, value hypothesis, feasibility score (1–100), key risks, and refinements.
2. **Market Research Agent (RAG-Enhanced)** — Analyzes market trends, estimates bottom-up/top-down **TAM / SAM / SOM**, customer needs, and market opportunities using FAISS vector retrieval over curated startup/VC playbooks.
3. **Competitor Analysis Agent** — Maps direct & indirect competitors, builds a feature comparison matrix, recommends differentiation moats, and produces a **4-quadrant Startup SWOT Analysis**.
4. **Business Model Agent** — Recommends optimal monetization model, revenue streams, 3 pricing tiers, customer acquisition channels, and a complete **9-block Business Model Canvas**.
5. **Financial Planning Agent** — Estimates one-time startup costs, monthly burn, 36-month revenue & cashflow projections, unit economics (CAC, LTV, LTV:CAC, Gross Margin), and exact **break-even month & customer count**.
6. **Investor Pitch Agent** — Synthesizes Executive Summary, Value Proposition, Business Strategy, 3-phase Go-To-Market Plan, Funding Recommendation, and a **10-Slide Investor Pitch Deck**.

### Engineering & Bonus Capabilities
- **Shared LangGraph State & Checkpointing**: Typed `StrategyAdvisorState` with `MemorySaver` + SQLite durable storage.
- **Human-in-the-Loop (HITL) Approval Gate**: Pauses before final Investor Pitch synthesis (`langgraph.types.interrupt`) so founders can review intermediate outputs, inject strategic feedback, or re-run upstream Business Model / Financial agents.
- **FAISS RAG Knowledge Base**: Indexes `backend/knowledge_base/*.md` benchmarks using Gemini embeddings (with deterministic local vector fallback).
- **One-Click Investor PDF Export**: Multi-page styled PDF report generated via `fpdf2`.
- **Persistent Session & Follow-Up Chat History**: SQLite-backed sidebar history and grounded Advisor Co-Pilot chat.
- **Live SSE Streaming**: Real-time node-by-node progress updates in the Next.js UI.
- **Offline Demo Mode**: Works automatically if `GOOGLE_API_KEY` is omitted (`DEMO_MODE=true`), and upgrades seamlessly to live Google Gemini 2.5 reasoning when a key is configured.

---

## Project Structure

```text
ai-startup-strategy-advisor/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph state, prompts, 6 agent nodes, graph orchestration
│   │   ├── api/             # FastAPI REST + SSE streaming endpoints
│   │   ├── schemas/         # Pydantic v2 structured output & API contracts
│   │   ├── services/        # Gemini LLM, FAISS RAG, SQLite memory, fpdf2 PDF export
│   │   ├── config.py        # Environment settings
│   │   ├── logging_config.py
│   │   └── main.py          # FastAPI entrypoint
│   ├── knowledge_base/      # Markdown playbooks indexed by FAISS
│   ├── tests/               # Pytest unit & API integration tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js App Router pages & styles
│   │   ├── components/      # Pipeline tracker, SWOT/Canvas grids, Financial charts, Chat
│   │   └── lib/             # TypeScript models & streaming API client
│   ├── package.json
│   └── vercel.json
├── docs/
│   ├── architecture.md      # Mermaid system & LangGraph architecture diagrams
│   ├── API.md               # REST & SSE API reference
│   ├── presentation.md      # 10-slide capstone presentation deck
│   └── DEMO_GUIDE.md        # 3-5 minute demo video script & screenshot checklist
└── render.yaml              # Render cloud deployment blueprint
```

---

## Quick Start (Local Development)

### 1. Backend (FastAPI + LangGraph)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY (or leave empty to run in Demo Mode)

uvicorn app.main:app --reload --port 8000
```

Interactive API docs will be available at:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 2. Frontend (Next.js)

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Running Backend Tests

```bash
cd backend
pytest -v
```

---

## Cloud Deployment (Render + Vercel)

- **Backend on Render**: Connect your GitHub repo and use `render.yaml` (Docker runtime on `backend/`). Set `GOOGLE_API_KEY` and `CORS_ORIGINS` (your Vercel URL) in Render's environment dashboard.
- **Frontend on Vercel**: Import `frontend/` as the root directory in Vercel, set `NEXT_PUBLIC_API_BASE_URL=https://<your-render-service>.onrender.com/api/v1`, and deploy.
