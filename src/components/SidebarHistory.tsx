"use client";

import { Plus, Trash2, Sparkles, Clock, CheckCircle2, PauseCircle, AlertTriangle } from "lucide-react";
import { SessionSummary } from "@/lib/types";

interface SidebarHistoryProps {
  sessions: SessionSummary[];
  activeSessionId: string | null;
  backendMode: "gemini" | "demo" | null;
  onSelectSession: (sessionId: string) => void;
  onNewStrategy: () => void;
  onDeleteSession: (sessionId: string) => void;
}

export function SidebarHistory({
  sessions,
  activeSessionId,
  backendMode,
  onSelectSession,
  onNewStrategy,
  onDeleteSession,
}: SidebarHistoryProps) {
  const statusIcon = (status: string) => {
    if (status === "completed") return <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />;
    if (status === "awaiting_approval") return <PauseCircle className="h-3.5 w-3.5 text-amber-400" />;
    if (status === "failed") return <AlertTriangle className="h-3.5 w-3.5 text-rose-400" />;
    return <Clock className="h-3.5 w-3.5 text-sky-400" />;
  };

  return (
    <aside className="flex h-full w-full flex-col border-r border-slate-800/80 bg-[#0b101b] lg:w-72 lg:shrink-0">
      <div className="border-b border-slate-800/80 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 shadow-md shadow-blue-900/30">
              <Sparkles className="h-4 w-4 text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-white">Strategy Advisor</h1>
              <p className="text-[11px] text-slate-400">6-Agent LangGraph Studio</p>
            </div>
          </div>
          {backendMode && (
            <span
              className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${
                backendMode === "gemini"
                  ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                  : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
              }`}
              title={
                backendMode === "gemini"
                  ? "Connected to Google Gemini"
                  : "Offline Demo Mode (add GOOGLE_API_KEY in backend/.env for live Gemini)"
              }
            >
              {backendMode}
            </span>
          )}
        </div>

        <button
          onClick={onNewStrategy}
          className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-3 py-2 text-xs font-semibold text-white transition hover:bg-blue-500"
        >
          <Plus className="h-4 w-4" />
          New Startup Strategy
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-3">
        <div className="mb-2 px-1 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
          Session History ({sessions.length})
        </div>
        {sessions.length === 0 ? (
          <p className="px-2 py-6 text-center text-xs text-slate-500">
            No saved strategies yet. Submit a startup idea to launch the 6-agent pipeline.
          </p>
        ) : (
          <div className="space-y-1.5">
            {sessions.map((s) => {
              const isActive = s.session_id === activeSessionId;
              return (
                <div
                  key={s.session_id}
                  onClick={() => onSelectSession(s.session_id)}
                  className={`group relative cursor-pointer rounded-lg border p-2.5 transition ${
                    isActive
                      ? "border-blue-500/50 bg-blue-500/10"
                      : "border-transparent bg-slate-900/40 hover:border-slate-800 hover:bg-slate-900/80"
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-1.5 min-w-0">
                      {statusIcon(s.status)}
                      <span className="truncate text-xs font-semibold text-slate-100">
                        {s.startup_name}
                      </span>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onDeleteSession(s.session_id);
                      }}
                      className="opacity-0 transition group-hover:opacity-100 text-slate-500 hover:text-rose-400"
                      title="Delete session"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <p className="mt-1 line-clamp-2 text-[11px] text-slate-400">
                    {s.idea_preview}
                  </p>
                  <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                    <span>{new Date(s.updated_at).toLocaleDateString()}</span>
                    {s.feasibility_score != null && (
                      <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-300">
                        Score: {s.feasibility_score}/100
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </aside>
  );
}
