"use client";

import { useState } from "react";
import {
  FileDown,
  Target,
  TrendingUp,
  Layers,
  DollarSign,
  Presentation,
  MessageSquare,
  Database,
  CheckCircle2,
  AlertTriangle,
} from "lucide-react";
import { StrategySession } from "@/lib/types";
import { getPdfExportUrl } from "@/lib/api";
import { FinancialCharts } from "./FinancialCharts";
import { AdvisorChat } from "./AdvisorChat";

interface StrategyDashboardProps {
  session: StrategySession;
}

type TabKey = "overview" | "market" | "canvas" | "financials" | "pitch" | "chat";

export function StrategyDashboard({ session }: StrategyDashboardProps) {
  const [tab, setTab] = useState<TabKey>("overview");
  const [activeSlide, setActiveSlide] = useState(0);

  const iv = session.idea_validation;
  const mr = session.market_research;
  const ca = session.competitor_analysis;
  const bm = session.business_model;
  const fp = session.financial_planning;
  const ip = session.investor_pitch;

  const tabs: { key: TabKey; label: string; icon: React.ReactNode; ready: boolean }[] = [
    { key: "overview", label: "Validation & Summary", icon: <Target className="h-3.5 w-3.5" />, ready: Boolean(iv) },
    { key: "market", label: "Market & Competitors", icon: <TrendingUp className="h-3.5 w-3.5" />, ready: Boolean(mr || ca) },
    { key: "canvas", label: "SWOT & Business Canvas", icon: <Layers className="h-3.5 w-3.5" />, ready: Boolean(ca || bm) },
    { key: "financials", label: "Financial Plan", icon: <DollarSign className="h-3.5 w-3.5" />, ready: Boolean(fp) },
    { key: "pitch", label: "Pitch Deck & GTM", icon: <Presentation className="h-3.5 w-3.5" />, ready: Boolean(ip) },
    { key: "chat", label: "Advisor Chat", icon: <MessageSquare className="h-3.5 w-3.5" />, ready: Boolean(iv) },
  ];

  return (
    <div className="space-y-5">
      {/* Header Banner */}
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-2xl border border-slate-800 bg-gradient-to-br from-[#0f172a] to-[#0b101b] p-5">
        <div className="max-w-2xl">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-blue-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-blue-300 border border-blue-500/30">
              {session.mode === "gemini" ? "Google Gemini" : "Offline Demo Mode"}
            </span>
            <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-[11px] text-slate-300">
              ID: {session.session_id}
            </span>
            {iv && (
              <span className="rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-300 border border-emerald-500/30">
                Feasibility: {iv.feasibility_score}/100
              </span>
            )}
          </div>
          <h2 className="mt-2 text-2xl font-bold text-white">
            {iv?.startup_name || "Analyzing Startup Strategy..."}
          </h2>
          <p className="mt-1 text-sm text-slate-300">
            {iv?.one_liner || session.idea}
          </p>
        </div>

        <a
          href={getPdfExportUrl(session.session_id)}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2.5 text-xs font-semibold text-white transition hover:border-blue-500 hover:bg-slate-800"
        >
          <FileDown className="h-4 w-4 text-blue-400" />
          Export Strategy PDF
        </a>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-800 pb-2">
        {tabs.map((t) => (
          <button
            key={t.key}
            disabled={!t.ready}
            onClick={() => setTab(t.key)}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-semibold transition ${
              tab === t.key
                ? "bg-blue-600 text-white shadow"
                : t.ready
                ? "text-slate-300 hover:bg-slate-800/80"
                : "cursor-not-allowed text-slate-600"
            }`}
          >
            {t.icon}
            {t.label}
          </button>
        ))}
      </div>

      {/* TAB 1: Overview & Validation */}
      {tab === "overview" && iv && (
        <div className="space-y-4">
          {ip && (
            <div className="rounded-xl border border-blue-500/30 bg-blue-500/5 p-5">
              <h3 className="text-sm font-bold text-blue-200">Executive Summary</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-200">{ip.executive_summary}</p>
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5">
                  <h4 className="text-xs font-semibold uppercase text-slate-400">Value Proposition</h4>
                  <p className="mt-1 text-xs leading-relaxed text-slate-200">{ip.value_proposition}</p>
                </div>
                <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3.5">
                  <h4 className="text-xs font-semibold uppercase text-slate-400">Business Strategy</h4>
                  <p className="mt-1 text-xs leading-relaxed text-slate-200">{ip.business_strategy}</p>
                </div>
              </div>
            </div>
          )}

          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
              <h3 className="text-sm font-semibold text-white">Problem Statement</h3>
              <p className="mt-2 text-xs leading-relaxed text-slate-300">{iv.problem_statement}</p>
              <h4 className="mt-4 text-xs font-semibold uppercase text-slate-400">Value Hypothesis</h4>
              <p className="mt-1 text-xs leading-relaxed text-slate-300">{iv.value_hypothesis}</p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-white">Feasibility Assessment</h3>
                <span className="rounded-lg bg-emerald-500/15 px-2.5 py-1 text-xs font-bold text-emerald-300">
                  {iv.feasibility_score} / 100
                </span>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-300">{iv.feasibility_verdict}</p>
              <h4 className="mt-4 text-xs font-semibold uppercase text-slate-400">Target Audience</h4>
              <ul className="mt-1.5 list-disc space-y-1 pl-4 text-xs text-slate-300">
                {iv.target_audience.map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <div className="rounded-xl border border-rose-500/20 bg-rose-500/5 p-4">
              <h3 className="flex items-center gap-1.5 text-sm font-semibold text-rose-200">
                <AlertTriangle className="h-4 w-4 text-rose-400" /> Key Risks to Validate
              </h3>
              <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                {iv.key_risks.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            </div>
            <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
              <h3 className="flex items-center gap-1.5 text-sm font-semibold text-emerald-200">
                <CheckCircle2 className="h-4 w-4 text-emerald-400" /> Suggested Improvements
              </h3>
              <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                {iv.suggested_improvements.map((imp, i) => (
                  <li key={i}>{imp}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Agent Execution Logs */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
            <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
              Agent Execution Audit Log
            </h3>
            <div className="space-y-1.5 text-xs">
              {session.execution_logs.map((log, i) => (
                <div
                  key={i}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-800/80 bg-[#090d16] px-3 py-2"
                >
                  <span className="font-semibold text-slate-200">{log.agent_name}</span>
                  <span className="text-slate-400">{log.summary}</span>
                  <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] text-slate-300">
                    {log.duration_ms} ms
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: Market & Competitors */}
      {tab === "market" && (
        <div className="space-y-5">
          {mr && (
            <>
              <div className="grid gap-3 md:grid-cols-3">
                {[
                  { label: "TAM (Total Addressable)", tier: mr.tam, color: "text-blue-300" },
                  { label: "SAM (Serviceable Addressable)", tier: mr.sam, color: "text-indigo-300" },
                  { label: "SOM (3-Year Obtainable)", tier: mr.som, color: "text-emerald-300" },
                ].map((item) => (
                  <div key={item.label} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                    <div className="text-xs text-slate-400">{item.label}</div>
                    <div className={`mt-1 text-2xl font-bold ${item.color}`}>{item.tier.value_usd}</div>
                    <p className="mt-2 text-xs leading-relaxed text-slate-300">{item.tier.methodology}</p>
                  </div>
                ))}
              </div>

              {mr.rag_sources_used.length > 0 && (
                <div className="flex flex-wrap items-center gap-2 rounded-xl border border-indigo-500/30 bg-indigo-500/5 px-4 py-2.5 text-xs">
                  <Database className="h-3.5 w-3.5 text-indigo-400" />
                  <span className="font-semibold text-indigo-200">FAISS RAG Sources:</span>
                  {mr.rag_sources_used.map((src, i) => (
                    <span key={i} className="rounded bg-indigo-500/20 px-2 py-0.5 text-[11px] text-indigo-200">
                      {src}
                    </span>
                  ))}
                </div>
              )}

              <div className="grid gap-4 md:grid-cols-3">
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                  <h4 className="text-sm font-semibold text-white">Market Trends</h4>
                  <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                    {mr.market_trends.map((t, i) => <li key={i}>{t}</li>)}
                  </ul>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                  <h4 className="text-sm font-semibold text-white">Customer Needs</h4>
                  <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                    {mr.customer_needs.map((n, i) => <li key={i}>{n}</li>)}
                  </ul>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                  <h4 className="text-sm font-semibold text-white">Market Opportunities</h4>
                  <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs text-slate-300">
                    {mr.market_opportunities.map((o, i) => <li key={i}>{o}</li>)}
                  </ul>
                </div>
              </div>
            </>
          )}

          {ca && (
            <div className="space-y-4">
              <h3 className="text-base font-bold text-white">Competitive Landscape &amp; Feature Matrix</h3>
              <div className="grid gap-4 md:grid-cols-3">
                {ca.competitors.map((comp, i) => (
                  <div key={i} className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="text-sm font-semibold text-white">{comp.name}</h4>
                      <span className="rounded bg-slate-800 px-2 py-0.5 text-[10px] uppercase text-slate-300">
                        {comp.competitor_type}
                      </span>
                    </div>
                    <div className="mt-1 text-xs font-medium text-blue-300">{comp.pricing_tier}</div>
                    <p className="mt-2 text-xs text-slate-400">{comp.description}</p>
                    <div className="mt-3 text-[11px]">
                      <div className="font-semibold text-emerald-300">Strengths:</div>
                      <ul className="list-disc pl-4 text-slate-300">
                        {comp.strengths.map((s, idx) => <li key={idx}>{s}</li>)}
                      </ul>
                      <div className="mt-2 font-semibold text-rose-300">Weaknesses:</div>
                      <ul className="list-disc pl-4 text-slate-300">
                        {comp.weaknesses.map((w, idx) => <li key={idx}>{w}</li>)}
                      </ul>
                    </div>
                  </div>
                ))}
              </div>

              <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-400">
                      <th className="py-2 pr-4">Capability</th>
                      <th className="py-2 pr-4 text-blue-300">Our Startup</th>
                      <th className="py-2">Competitors</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/70">
                    {ca.feature_comparison.map((row, i) => (
                      <tr key={i}>
                        <td className="py-2.5 pr-4 font-semibold text-white">{row.feature}</td>
                        <td className="py-2.5 pr-4 text-emerald-300">{row.our_startup}</td>
                        <td className="py-2.5 text-slate-400">{row.competitors_summary}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: SWOT & Business Model Canvas */}
      {tab === "canvas" && (
        <div className="space-y-6">
          {ca && (
            <div>
              <h3 className="mb-3 text-base font-bold text-white">Startup SWOT Analysis</h3>
              <div className="grid gap-3 md:grid-cols-2">
                {[
                  { title: "Strengths", items: ca.swot_analysis.strengths, style: "border-emerald-500/30 bg-emerald-500/5 text-emerald-200" },
                  { title: "Weaknesses", items: ca.swot_analysis.weaknesses, style: "border-amber-500/30 bg-amber-500/5 text-amber-200" },
                  { title: "Opportunities", items: ca.swot_analysis.opportunities, style: "border-blue-500/30 bg-blue-500/5 text-blue-200" },
                  { title: "Threats", items: ca.swot_analysis.threats, style: "border-rose-500/30 bg-rose-500/5 text-rose-200" },
                ].map((q) => (
                  <div key={q.title} className={`rounded-xl border p-4 ${q.style}`}>
                    <h4 className="text-sm font-bold">{q.title}</h4>
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-200">
                      {q.items.map((item, i) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}

          {bm && (
            <div className="space-y-5">
              <div>
                <h3 className="text-base font-bold text-white">
                  Business Model Canvas — {bm.recommended_model}
                </h3>
                <p className="mt-1 text-xs text-slate-400">{bm.pricing_rationale}</p>
              </div>

              {/* 9-Block BMC Grid */}
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {[
                  { title: "Key Partners", items: bm.business_model_canvas.key_partners },
                  { title: "Key Activities", items: bm.business_model_canvas.key_activities },
                  { title: "Key Resources", items: bm.business_model_canvas.key_resources },
                  { title: "Value Propositions", items: bm.business_model_canvas.value_propositions },
                  { title: "Customer Relationships", items: bm.business_model_canvas.customer_relationships },
                  { title: "Channels", items: bm.business_model_canvas.channels },
                  { title: "Customer Segments", items: bm.business_model_canvas.customer_segments },
                  { title: "Cost Structure", items: bm.business_model_canvas.cost_structure },
                  { title: "Revenue Streams", items: bm.business_model_canvas.revenue_streams },
                ].map((block) => (
                  <div key={block.title} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
                    <h4 className="text-xs font-bold uppercase tracking-wide text-blue-300">
                      {block.title}
                    </h4>
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-300">
                      {block.items.map((item, i) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>
                ))}
              </div>

              {/* Pricing Tiers */}
              <div>
                <h4 className="mb-3 text-sm font-bold text-white">Pricing Strategy Tiers</h4>
                <div className="grid gap-3 md:grid-cols-3">
                  {bm.pricing_tiers.map((tier, i) => (
                    <div key={i} className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                      <div className="text-xs font-semibold text-slate-400">{tier.target_segment}</div>
                      <div className="mt-1 text-lg font-bold text-white">{tier.tier_name}</div>
                      <div className="text-base font-bold text-emerald-300">{tier.price}</div>
                      <ul className="mt-3 list-disc space-y-1 pl-4 text-xs text-slate-300">
                        {tier.included_features.map((f, idx) => <li key={idx}>{f}</li>)}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 4: Financials */}
      {tab === "financials" && fp && <FinancialCharts data={fp} />}

      {/* TAB 5: Investor Pitch & GTM */}
      {tab === "pitch" && ip && (
        <div className="space-y-6">
          {/* Funding Ask */}
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/5 p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="text-xs font-semibold uppercase tracking-wide text-emerald-300">
                  Recommended Funding Round ({ip.funding_recommendation.stage})
                </div>
                <div className="mt-1 text-2xl font-bold text-white">
                  {ip.funding_recommendation.recommended_raise_usd}{" "}
                  <span className="text-sm font-normal text-slate-300">
                    for {ip.funding_recommendation.runway_months} months runway
                  </span>
                </div>
              </div>
            </div>
            <ul className="mt-3 list-disc space-y-1 pl-4 text-xs text-slate-200">
              {ip.funding_recommendation.use_of_funds.map((u, i) => <li key={i}>{u}</li>)}
            </ul>
          </div>

          {/* GTM Roadmap */}
          <div>
            <h3 className="mb-3 text-base font-bold text-white">Go-To-Market Roadmap</h3>
            <div className="grid gap-3 md:grid-cols-3">
              {ip.go_to_market_plan.map((phase, i) => (
                <div key={i} className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
                  <div className="text-xs font-semibold text-blue-300">{phase.timeline}</div>
                  <h4 className="mt-1 text-sm font-bold text-white">{phase.phase_name}</h4>
                  <div className="mt-2 text-[11px] font-semibold text-slate-400">Objectives</div>
                  <ul className="list-disc pl-4 text-xs text-slate-300">
                    {phase.objectives.map((o, idx) => <li key={idx}>{o}</li>)}
                  </ul>
                  <div className="mt-2 text-[11px] font-semibold text-slate-400">Tactics</div>
                  <ul className="list-disc pl-4 text-xs text-slate-300">
                    {phase.tactics.map((t, idx) => <li key={idx}>{t}</li>)}
                  </ul>
                </div>
              ))}
            </div>
          </div>

          {/* Interactive 10-Slide Pitch Deck */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-base font-bold text-white">
                Investor Pitch Deck ({ip.pitch_deck_slides.length} Slides)
              </h3>
              <div className="flex flex-wrap gap-1">
                {ip.pitch_deck_slides.map((s, idx) => (
                  <button
                    key={s.slide_number}
                    onClick={() => setActiveSlide(idx)}
                    className={`h-7 w-7 rounded text-xs font-bold transition ${
                      activeSlide === idx
                        ? "bg-blue-600 text-white"
                        : "bg-slate-800 text-slate-300 hover:bg-slate-700"
                    }`}
                  >
                    {s.slide_number}
                  </button>
                ))}
              </div>
            </div>

            {ip.pitch_deck_slides[activeSlide] && (
              <div className="rounded-xl border border-slate-700 bg-[#090d16] p-6">
                <div className="text-xs font-semibold uppercase text-blue-400">
                  Slide {ip.pitch_deck_slides[activeSlide].slide_number} of {ip.pitch_deck_slides.length}
                </div>
                <h4 className="mt-1 text-xl font-bold text-white">
                  {ip.pitch_deck_slides[activeSlide].title}
                </h4>
                <ul className="mt-4 list-disc space-y-2 pl-5 text-sm text-slate-200">
                  {ip.pitch_deck_slides[activeSlide].key_points.map((kp, i) => (
                    <li key={i}>{kp}</li>
                  ))}
                </ul>
                <div className="mt-5 rounded-lg border border-slate-800 bg-slate-900/70 p-3 text-xs text-slate-400">
                  <span className="font-semibold text-slate-300">Speaker Note: </span>
                  {ip.pitch_deck_slides[activeSlide].speaker_note}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 6: Advisor Chat */}
      {tab === "chat" && (
        <AdvisorChat
          sessionId={session.session_id}
          startupName={iv?.startup_name || "Your Startup"}
        />
      )}
    </div>
  );
}
