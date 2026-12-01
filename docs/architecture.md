# System Architecture

## High-Level Platform Architecture

```mermaid
flowchart TB
    User["Founder / User (Browser)"] --> NextJS["Next.js 15 Frontend (TypeScript + Tailwind)"]
    NextJS -- "REST + SSE Stream" --> FastAPI["FastAPI Backend (/api/v1)"]

    subgraph Orchestration["LangGraph Multi-Agent Engine"]
        State["Shared StrategyAdvisorState + MemorySaver"]
        A1["1. Idea Validation Agent"] --> A2["2. Market Research Agent"]
        A2 --> A3["3. Competitor Analysis & SWOT Agent"]
        A3 --> A4["4. Business Model & Canvas Agent"]
        A4 --> A5["5. Financial Planning Agent"]
        A5 --> HITL{"Human-in-the-Loop Approval Gate"}
        HITL -- "Re-run BM / Financials" --> A4
        HITL -- "Approved" --> A6["6. Investor Pitch Agent"]
    end

    FastAPI --> Orchestration
    A1 & A2 & A3 & A4 & A5 & A6 --> Gemini["Google Gemini LLM (Structured Pydantic Outputs)"]
    A2 & A4 & A5 & A6 --> RAG["FAISS Vector Store (Startup Knowledge Base)"]
    FastAPI --> SQLite["SQLite Persistence (Sessions & Chat History)"]
    FastAPI --> PDF["fpdf2 Report Generator (Investor PDF)"]
```

## Sequence Flow (Human-in-the-Loop + Follow-Up Chat)

```mermaid
sequenceDiagram
    participant U as Founder UI
    participant API as FastAPI Server
    participant LG as LangGraph Workflow
    participant RAG as FAISS Knowledge Base
    participant DB as SQLite Store

    U->>API: POST /api/v1/sessions/analyze-stream
    API->>DB: Create session (status=running)
    API->>LG: stream_initial(idea, require_human_approval=true)
    LG->>LG: Run Agent 1 (Idea Validation)
    LG->>RAG: Retrieve TAM/SAM/SOM & SaaS benchmarks
    LG->>LG: Run Agents 2 -> 3 -> 4 -> 5
    LG-->>API: interrupt() at human_approval node
    API->>DB: Save state (status=awaiting_approval)
    API-->>U: SSE event: awaiting_approval

    U->>API: POST /api/v1/sessions/{id}/approve (feedback)
    API->>LG: Command(resume={approved: true, feedback})
    LG->>LG: Run Agent 6 (Investor Pitch + 10-Slide Deck)
    API->>DB: Save state (status=completed)
    API-->>U: Completed StrategySessionResponse

    U->>API: GET /api/v1/sessions/{id}/export/pdf
    API-->>U: Multi-page PDF Report

    U->>API: POST /api/v1/sessions/{id}/chat
    API->>DB: Load session context + history
    API-->>U: Grounded Advisor Co-Pilot reply
```
