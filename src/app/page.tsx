"use client";

import { useEffect, useState } from "react";
import {
  AnalyzePayload,
  approveSession,
  deleteSession,
  fetchHealth,
  getSession,
  listSessions,
  streamAnalyzeIdea,
} from "@/lib/api";
import { SessionSummary, StrategySession } from "@/lib/types";
import { SidebarHistory } from "@/components/SidebarHistory";
import { IdeaForm } from "@/components/IdeaForm";
import { AgentPipelineTracker } from "@/components/AgentPipelineTracker";
import { HumanApprovalBanner } from "@/components/HumanApprovalBanner";
import { StrategyDashboard } from "@/components/StrategyDashboard";

export default function HomePage() {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [activeSession, setActiveSession] = useState<StrategySession | null>(null);
  const [activeNode, setActiveNode] = useState<string | null>(null);
  const [backendMode, setBackendMode] = useState<"gemini" | "demo" | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [isApproving, setIsApproving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshHistory = async () => {
    try {
      const items = await listSessions();
      setSessions(items);
    } catch {
      // Backend might still be booting
    }
  };

  useEffect(() => {
    fetchHealth()
      .then((h) => setBackendMode(h.mode))
      .catch(() => setBackendMode(null));
    refreshHistory();
  }, []);

  const handleAnalyze = async (payload: AnalyzePayload) => {
    setError(null);
    setIsRunning(true);
    setActiveNode("idea_validation");
    try {
      const finalSess = await streamAnalyzeIdea(payload, (evt) => {
        if (evt.node) setActiveNode(evt.node);
        if (evt.session) setActiveSession(evt.session);
      });
      setActiveSession(finalSess);
      await refreshHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run strategy analysis");
    } finally {
      setIsRunning(false);
      setActiveNode(null);
    }
  };

  const handleApprove = async (payload: {
    approved: boolean;
    founder_feedback?: string;
    regenerate_agent?: "business_model" | "financial_planning" | null;
  }) => {
    if (!activeSession) return;
    setIsApproving(true);
    setError(null);
    try {
      const updated = await approveSession(activeSession.session_id, payload);
      setActiveSession(updated);
      await refreshHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Approval failed");
    } finally {
      setIsApproving(false);
    }
  };

  const handleSelectSession = async (sessionId: string) => {
    setError(null);
    try {
      const loaded = await getSession(sessionId);
      setActiveSession(loaded);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load session");
    }
  };

  const handleDeleteSession = async (sessionId: string) => {
    try {
      await deleteSession(sessionId);
      if (activeSession?.session_id === sessionId) {
        setActiveSession(null);
      }
      await refreshHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete session");
    }
  };

  return (
    <div className="flex min-h-screen flex-col lg:h-screen lg:flex-row lg:overflow-hidden">
      <SidebarHistory
        sessions={sessions}
        activeSessionId={activeSession?.session_id || null}
        backendMode={backendMode}
        onSelectSession={handleSelectSession}
        onNewStrategy={() => {
          setActiveSession(null);
          setError(null);
        }}
        onDeleteSession={handleDeleteSession}
      />

      <main className="flex-1 overflow-y-auto bg-[#090d16] p-5 lg:p-8">
        {error && (
          <div className="mb-5 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-200">
            {error}
          </div>
        )}

        {!activeSession ? (
          <div className="py-6">
            <IdeaForm isRunning={isRunning} onSubmit={handleAnalyze} />
          </div>
        ) : (
          <div className="mx-auto max-w-6xl space-y-5">
            <AgentPipelineTracker session={activeSession} activeNode={activeNode} />

            {activeSession.status === "awaiting_approval" && (
              <HumanApprovalBanner isSubmitting={isApproving} onApprove={handleApprove} />
            )}

            <StrategyDashboard session={activeSession} />
          </div>
        )}
      </main>
    </div>
  );
}
