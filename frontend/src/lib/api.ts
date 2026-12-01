import { ChatMessage, SessionSummary, StrategySession } from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

export interface HealthResponse {
  status: string;
  mode: "gemini" | "demo";
  gemini_model: string;
  knowledge_base_chunks: number;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
  if (!res.ok) throw new Error("Backend API unreachable");
  return res.json();
}

export async function listSessions(): Promise<SessionSummary[]> {
  const res = await fetch(`${API_BASE}/sessions`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load session history");
  return res.json();
}

export async function getSession(sessionId: string): Promise<StrategySession> {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Session not found");
  return res.json();
}

export async function deleteSession(sessionId: string): Promise<void> {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to delete session");
}

export interface AnalyzePayload {
  idea: string;
  target_market?: string;
  initial_budget_usd?: number;
  require_human_approval: boolean;
}

export async function streamAnalyzeIdea(
  payload: AnalyzePayload,
  onUpdate: (event: {
    event: string;
    node?: string;
    session: StrategySession;
    detail?: string;
  }) => void
): Promise<StrategySession> {
  const res = await fetch(`${API_BASE}/sessions/analyze-stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok || !res.body) {
    const text = await res.text();
    throw new Error(text || "Failed to start multi-agent analysis");
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let latestSession: StrategySession | null = null;

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const lines = buffer.split("\n\n");
    buffer = lines.pop() || "";

    for (const block of lines) {
      const dataLine = block
        .split("\n")
        .find((line) => line.startsWith("data: "));
      if (!dataLine) continue;
      const parsed = JSON.parse(dataLine.slice(6));
      if (parsed.session) {
        latestSession = parsed.session;
      }
      onUpdate(parsed);
      if (parsed.event === "error") {
        throw new Error(parsed.detail || "Workflow error");
      }
    }
  }

  if (!latestSession) {
    throw new Error("Stream ended without session payload");
  }
  return latestSession;
}

export async function approveSession(
  sessionId: string,
  payload: {
    approved: boolean;
    founder_feedback?: string;
    regenerate_agent?: "business_model" | "financial_planning" | null;
  }
): Promise<StrategySession> {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/approve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to approve and finalize strategy");
  }
  return res.json();
}

export async function getChatHistory(sessionId: string): Promise<ChatMessage[]> {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/chat`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to load chat history");
  return res.json();
}

export async function sendChatMessage(
  sessionId: string,
  message: string
): Promise<{ user_message: ChatMessage; assistant_message: ChatMessage }> {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to send message");
  }
  return res.json();
}

export function getPdfExportUrl(sessionId: string): string {
  return `${API_BASE}/sessions/${sessionId}/export/pdf`;
}
