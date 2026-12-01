# API Documentation

Base URL: `http://127.0.0.1:8000/api/v1` (Interactive OpenAPI docs at `/docs` and `/redoc`).

## Endpoints

### 1. Health Check
`GET /health`
Returns server status, active mode (`gemini` or `demo`), configured Gemini model, and indexed FAISS chunk count.

### 2. Analyze Startup Idea (Synchronous)
`POST /sessions/analyze`
```json
{
  "idea": "AI-powered clinical documentation assistant for dental clinics",
  "target_market": "United States",
  "initial_budget_usd": 25000,
  "require_human_approval": true
}
```
Returns `StrategySessionResponse`. When `require_human_approval` is `true`, stops at `status: "awaiting_approval"` after Agents 1–5 complete.

### 3. Analyze Startup Idea (SSE Stream)
`POST /sessions/analyze-stream`
Same request body as `/sessions/analyze`. Streams `text/event-stream` events:
- `session_created`
- `agent_completed` (with `node` name and updated `session`)
- `awaiting_approval`
- `stream_end`
- `error`

### 4. Approve / Resume Human-in-the-Loop Gate
`POST /sessions/{session_id}/approve`
```json
{
  "approved": true,
  "founder_feedback": "Emphasize multi-clinic DSO annual contracts",
  "regenerate_agent": null
}
```
`regenerate_agent` may optionally be `"business_model"` or `"financial_planning"` to re-run upstream agents with the founder's feedback before generating the final Investor Pitch.

### 5. List & Retrieve Sessions
- `GET /sessions?limit=50` — Returns `SessionSummary[]` ordered by `updated_at DESC`.
- `GET /sessions/{session_id}` — Returns full `StrategySessionResponse`.
- `DELETE /sessions/{session_id}` — Deletes a session and its chat messages.

### 6. Export Strategy PDF
`GET /sessions/{session_id}/export/pdf`
Returns `application/pdf` attachment containing all 6 agent sections, SWOT, Business Model Canvas, Financial Forecast, and 10-Slide Pitch Deck.

### 7. Advisor Follow-Up Chat
- `GET /sessions/{session_id}/chat` — Returns persistent `ChatMessage[]`.
- `POST /sessions/{session_id}/chat` — Body `{"message": "..."}` -> Returns grounded `ChatResponse`.

### 8. Inspect FAISS RAG Knowledge Base
`GET /rag/search?q=TAM+SAM+SOM&top_k=3`
Returns top-k retrieved markdown benchmark chunks and similarity scores.
