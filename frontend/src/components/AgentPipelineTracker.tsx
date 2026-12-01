"use client";

import { CheckCircle2, Loader2, PauseCircle, Circle, AlertCircle } from "lucide-react";
import { StrategySession } from "@/lib/types";

const PIPELINE_STEPS = [
  { key: "idea_validation", label: "1. Idea Validation", role: "Feasibility & ICP" },
  { key: "market_research", label: "2. Market Research", role: "TAM/SAM/SOM + RAG" },
  { key: "competitor_analysis", label: "3. Competitor & SWOT", role: "Moat & Landscape" },
  { key: "business_model", label: "4. Business Model", role: "Pricing & 9-Block BMC" },
  { key: "financial_planning", label: "5. Financial Plan", role: "Burn & Break-Even" },
  { key: "human_approval", label: "Approval Gate", role: "Founder Review" },
  { key: "investor_pitch", label: "6. Investor Pitch", role: "GTM & 10-Slide Deck" },
] as const;

interface AgentPipelineTrackerProps {
  session: StrategySession;
  activeNode?: string | null;
}

export function AgentPipelineTracker({ session, activeNode }: AgentPipelineTrackerProps) {
  const getStepStatus = (key: string) => {
    if (key === "human_approval") {
      if (session.status === "awaiting_approval") return "paused";
      if (session.investor_pitch) return "done";
      if (session.financial_planning && session.status === "running") return "active";
      return "pending";
    }
    const hasOutput = Boolean((session as unknown as Record<string, unknown>)[key]);
    if (hasOutput) return "done";
    if (session.status === "failed" && activeNode === key) return "failed";
    if (session.status === "running") {
      if (activeNode === key) return "active";
      // Infer next running step sequentially
      const keys = ["idea_validation", "market_research", "competitor_analysis", "business_model", "financial_planning", "investor_pitch"];
      const idx = keys.indexOf(key);
      const prevDone = idx === 0 || Boolean((session as unknown as Record<string, unknown>)[keys[idx - 1]]);
      if (prevDone && !hasOutput) return "active";
    }
    return "pending";
  };

  return (
    <div className="rounded-xl border border-slate-800 bg-[#0e1422] p-4">
      <div className="mb-3 flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          LangGraph Multi-Agent Orchestration Trace
        </span>
        <span className="text-xs text-slate-400">
          {session.execution_logs.length} steps logged
        </span>
      </div>

      <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-7">
        {PIPELINE_STEPS.map((step) => {
          const st = getStepStatus(step.key);
          return (
            <div
              key={step.key}
              className={`rounded-lg border p-2.5 transition ${
                st === "done"
                  ? "border-emerald-500/30 bg-emerald-500/5"
                  : st === "active"
                  ? "border-blue-500/50 bg-blue-500/10"
                  : st === "paused"
                  ? "border-amber-500/50 bg-amber-500/10"
                  : st === "failed"
                  ? "border-rose-500/50 bg-rose-500/10"
                  : "border-slate-800/80 bg-slate-900/40 opacity-65"
              }`}
            >
              <div className="flex items-center gap-1.5">
                {st === "done" && <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-400" />}
                {st === "active" && <Loader2 className="h-3.5 w-3.5 shrink-0 animate-spin text-blue-400" />}
                {st === "paused" && <PauseCircle className="h-3.5 w-3.5 shrink-0 text-amber-400" />}
                {st === "failed" && <AlertCircle className="h-3.5 w-3.5 shrink-0 text-rose-400" />}
                {st === "pending" && <Circle className="h-3.5 w-3.5 shrink-0 text-slate-600" />}
                <span className="truncate text-[11px] font-semibold text-slate-100">
                  {step.label}
                </span>
              </div>
              <p className="mt-1 truncate text-[10px] text-slate-400">{step.role}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
