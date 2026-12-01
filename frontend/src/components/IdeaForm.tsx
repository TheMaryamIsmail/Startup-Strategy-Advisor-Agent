"use client";

import { useState } from "react";
import { Rocket, ShieldCheck, Lightbulb } from "lucide-react";
import { AnalyzePayload } from "@/lib/api";

interface IdeaFormProps {
  isRunning: boolean;
  onSubmit: (payload: AnalyzePayload) => void;
}

const SAMPLE_IDEAS = [
  {
    label: "AI Dental Scribe",
    idea: "An AI-powered clinical documentation and insurance coding assistant for independent dental clinics that transcribes chairside notes into structured treatment plans and billing codes in real time.",
    market: "United States SMB Dental Clinics",
    budget: "25000",
  },
  {
    label: "ESG Carbon Copilot",
    idea: "Automated supply-chain carbon accounting and EU CSRD compliance reporting SaaS for mid-sized European manufacturers using ERP invoice ingestion.",
    market: "European Union Manufacturing",
    budget: "45000",
  },
  {
    label: "Cold-Chain Logistics AI",
    idea: "Predictive spoilage prevention and dynamic route optimization platform for regional pharmaceutical and perishable food distributors.",
    market: "North America & UK Cold-Chain",
    budget: "35000",
  },
];

export function IdeaForm({ isRunning, onSubmit }: IdeaFormProps) {
  const [idea, setIdea] = useState("");
  const [targetMarket, setTargetMarket] = useState("");
  const [budget, setBudget] = useState("");
  const [requireApproval, setRequireApproval] = useState(true);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (idea.trim().length < 10 || isRunning) return;
    onSubmit({
      idea: idea.trim(),
      target_market: targetMarket.trim() || undefined,
      initial_budget_usd: budget ? Number(budget) : undefined,
      require_human_approval: requireApproval,
    });
  };

  return (
    <div className="mx-auto max-w-3xl rounded-2xl border border-slate-800 bg-[#0e1422] p-6 shadow-xl">
      <div className="mb-5">
        <div className="inline-flex items-center gap-2 rounded-full border border-blue-500/30 bg-blue-500/10 px-3 py-1 text-xs font-medium text-blue-300">
          <Lightbulb className="h-3.5 w-3.5" />
          6-Agent Collaborative Venture Pipeline
        </div>
        <h2 className="mt-3 text-2xl font-bold text-white">
          Transform Your Startup Idea Into an Investor-Ready Strategy
        </h2>
        <p className="mt-1 text-sm text-slate-400">
          Six specialized LangGraph agents will validate your concept, size TAM/SAM/SOM using RAG benchmarks, analyze competitors &amp; SWOT, build a Business Model Canvas, forecast financials, and draft your 10-slide pitch deck.
        </p>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <span className="text-xs font-medium text-slate-400">Try a sample:</span>
        {SAMPLE_IDEAS.map((sample) => (
          <button
            key={sample.label}
            type="button"
            onClick={() => {
              setIdea(sample.idea);
              setTargetMarket(sample.market);
              setBudget(sample.budget);
            }}
            className="rounded-md border border-slate-700 bg-slate-800/70 px-2.5 py-1 text-xs text-slate-200 transition hover:border-blue-500/60 hover:bg-slate-800"
          >
            {sample.label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-300">
            Startup Idea Description *
          </label>
          <textarea
            required
            minLength={10}
            rows={4}
            value={idea}
            onChange={(e) => setIdea(e.target.value)}
            placeholder="Describe the problem you are solving, your proposed product, and who experiences this pain..."
            className="w-full rounded-xl border border-slate-700 bg-[#090d16] p-3 text-sm text-slate-100 placeholder-slate-500 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-300">
              Target Market / Geography (Optional)
            </label>
            <input
              type="text"
              value={targetMarket}
              onChange={(e) => setTargetMarket(e.target.value)}
              placeholder="e.g. US Healthcare SMBs, Global B2B SaaS"
              className="w-full rounded-xl border border-slate-700 bg-[#090d16] px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-300">
              Initial Capital / Budget USD (Optional)
            </label>
            <input
              type="number"
              min={0}
              step={500}
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
              placeholder="e.g. 25000"
              className="w-full rounded-xl border border-slate-700 bg-[#090d16] px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-slate-800 bg-slate-900/50 p-3">
          <input
            type="checkbox"
            checked={requireApproval}
            onChange={(e) => setRequireApproval(e.target.checked)}
            className="mt-0.5 h-4 w-4 rounded border-slate-600 bg-slate-800 text-blue-600 focus:ring-blue-500"
          />
          <div className="text-xs">
            <div className="flex items-center gap-1.5 font-semibold text-slate-200">
              <ShieldCheck className="h-3.5 w-3.5 text-amber-400" />
              Enable Human-in-the-Loop Approval Gate
            </div>
            <p className="mt-0.5 text-slate-400">
              Pause after Financial Planning so you can review intermediate outputs, inject founder feedback, or regenerate models before the Investor Pitch Agent generates the final report.
            </p>
          </div>
        </label>

        <button
          type="submit"
          disabled={isRunning || idea.trim().length < 10}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-900/30 transition hover:from-blue-500 hover:to-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Rocket className="h-4 w-4" />
          {isRunning ? "Running Multi-Agent Pipeline..." : "Launch 6-Agent Strategy Analysis"}
        </button>
      </form>
    </div>
  );
}
