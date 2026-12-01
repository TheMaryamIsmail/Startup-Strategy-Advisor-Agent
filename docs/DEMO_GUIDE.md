# Demo Video Script (3–5 Minutes) & Screenshot Checklist

## 3–5 Minute Demo Video Script

### 0:00 – 0:45 | Introduction & Architecture Overview
- Show the project README / architecture diagram (`docs/architecture.md`).
- Explain the business problem and why 6 specialized LangGraph agents sharing typed state outperform single-turn chat prompts.

### 0:45 – 1:45 | Idea Intake & Live Multi-Agent Streaming
- Open `http://localhost:3000`.
- Click **"AI Dental Scribe"** sample (or type a custom startup idea), ensure **Human-in-the-Loop Approval Gate** is checked, and click **Launch 6-Agent Strategy Analysis**.
- Point out the **LangGraph Pipeline Tracker** lighting up sequentially as Agents 1–5 execute and log latency (`ms`).

### 1:45 – 2:45 | Human-in-the-Loop Review Gate
- Show the workflow pausing cleanly at `awaiting_approval`.
- Briefly tour **Market & Competitors** (TAM/SAM/SOM + FAISS RAG sources badge), **SWOT & Business Canvas** (4-quadrant SWOT + 9-block grid), and **Financial Plan** (36-month bar chart + Break-Even KPI).
- Type founder feedback (e.g. *"Focus on multi-clinic DSO groups and highlight HIPAA compliance"*) and click **Approve & Generate Final Pitch Report**.

### 2:45 – 3:45 | Final Pitch Deck, PDF Export & Advisor Chat
- Open **Pitch Deck & GTM** tab: step through the 10-slide pitch deck and speaker notes.
- Click **Export Strategy PDF** and open the downloaded multi-page PDF report.
- Open **Advisor Chat**, ask *"How can we reduce our initial CAC?"*, and show the grounded response persisted in SQLite.

### 3:45 – 4:15 | API Docs & Tests Wrap-up
- Briefly show `http://127.0.0.1:8000/docs` (FastAPI Swagger UI) and `pytest -v` passing in terminal.

---

## Required Screenshots Checklist
1. `01-idea-intake.png` — Startup idea form with sample presets & HITL toggle.
2. `02-pipeline-hitl-pause.png` — LangGraph pipeline tracker paused at the Human Approval Gate.
3. `03-market-competitors.png` — TAM/SAM/SOM cards, FAISS RAG sources, and competitor comparison table.
4. `04-swot-and-canvas.png` — 4-quadrant SWOT matrix and 9-block Business Model Canvas.
5. `05-financial-charts.png` — 36-month Revenue vs. Expense chart and Break-Even KPIs.
6. `06-pitch-deck-viewer.png` — Interactive 10-slide Investor Pitch Deck + PDF Export button.
7. `07-advisor-chat.png` — Follow-up Q&A chat co-pilot with session history sidebar.
8. `08-swagger-api-docs.png` — FastAPI `/docs` OpenAPI specification.
