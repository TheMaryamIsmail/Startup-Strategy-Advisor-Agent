"use client";

import { useState } from "react";
import { ShieldAlert, Check, RefreshCw } from "lucide-react";

interface HumanApprovalBannerProps {
  isSubmitting: boolean;
  onApprove: (payload: {
    approved: boolean;
    founder_feedback?: string;
    regenerate_agent?: "business_model" | "financial_planning" | null;
  }) => void;
}

export function HumanApprovalBanner({ isSubmitting, onApprove }: HumanApprovalBannerProps) {
  const [feedback, setFeedback] = useState("");
  const [regenAgent, setRegenAgent] = useState<"" | "business_model" | "financial_planning">("");

  return (
    <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-5 shadow-lg">
      <div className="flex items-start gap-3">
        <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
        <div className="flex-1">
          <h3 className="text-sm font-bold text-amber-200">
            Human-in-the-Loop Checkpoint: Review Before Final Investor Pitch Generation
          </h3>
          <p className="mt-1 text-xs text-amber-100/80">
            Agents 1–5 have finished. Inspect the Validation, Market Sizing, SWOT, Business Model Canvas, and Financial Plan tabs below. Add optional strategic feedback or regenerate an upstream model before synthesizing the final Investor Pitch &amp; Report.
          </p>

          <div className="mt-3 grid gap-3 sm:grid-cols-3">
            <div className="sm:col-span-2">
              <input
                type="text"
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                placeholder="Optional founder guidance (e.g., 'Target enterprise annual contracts and highlight SOC2 compliance')"
                className="w-full rounded-lg border border-amber-500/30 bg-[#090d16] px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:border-amber-400 focus:outline-none"
              />
            </div>
            <select
              value={regenAgent}
              onChange={(e) => setRegenAgent(e.target.value as "" | "business_model" | "financial_planning")}
              className="rounded-lg border border-amber-500/30 bg-[#090d16] px-3 py-2 text-xs text-slate-200 focus:border-amber-400 focus:outline-none"
            >
              <option value="">Proceed straight to Investor Pitch</option>
              <option value="business_model">Re-run Business Model + Financials first</option>
              <option value="financial_planning">Re-run Financial Plan first</option>
            </select>
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-2">
            <button
              disabled={isSubmitting}
              onClick={() =>
                onApprove({
                  approved: true,
                  founder_feedback: feedback.trim() || undefined,
                  regenerate_agent: regenAgent || null,
                })
              }
              className="inline-flex items-center gap-1.5 rounded-lg bg-amber-500 px-4 py-2 text-xs font-bold text-slate-950 transition hover:bg-amber-400 disabled:opacity-50"
            >
              {isSubmitting ? (
                <>
                  <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                  Finalizing Strategy...
                </>
              ) : (
                <>
                  <Check className="h-3.5 w-3.5" />
                  Approve &amp; Generate Final Pitch Report
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
