"use client";

import { FinancialPlanningOutput } from "@/lib/types";

interface FinancialChartsProps {
  data: FinancialPlanningOutput;
}

const fmtUSD = (val: number) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(val);

export function FinancialCharts({ data }: FinancialChartsProps) {
  const maxVal = Math.max(
    1,
    ...data.revenue_forecast.flatMap((p) => [p.monthly_revenue_usd, p.monthly_expenses_usd])
  );

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="text-xs text-slate-400">Initial Startup Cost</div>
          <div className="mt-1 text-xl font-bold text-white">
            {fmtUSD(data.total_startup_cost_usd)}
          </div>
          <div className="mt-1 text-[11px] text-slate-500">One-time MVP &amp; launch</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="text-xs text-slate-400">Monthly Base Burn</div>
          <div className="mt-1 text-xl font-bold text-rose-300">
            {fmtUSD(data.total_monthly_burn_usd)}
          </div>
          <div className="mt-1 text-[11px] text-slate-500">Fixed + initial ops</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="text-xs text-slate-400">Break-Even Point</div>
          <div className="mt-1 text-xl font-bold text-emerald-300">
            Month {data.break_even_months}
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            {data.break_even_customers} paying customers
          </div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="text-xs text-slate-400">Unit Economics (LTV:CAC)</div>
          <div className="mt-1 text-xl font-bold text-blue-300">
            {data.unit_economics.ltv_cac_ratio.toFixed(1)}x
          </div>
          <div className="mt-1 text-[11px] text-slate-500">
            CAC {fmtUSD(data.unit_economics.estimated_cac_usd)} · LTV{" "}
            {fmtUSD(data.unit_economics.estimated_ltv_usd)} · GM{" "}
            {data.unit_economics.gross_margin_pct.toFixed(0)}%
          </div>
        </div>
      </div>

      {/* Revenue vs Expense Bar Visualization */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h4 className="text-sm font-semibold text-white">
            36-Month Monthly Revenue vs. Operating Expenses
          </h4>
          <div className="flex items-center gap-4 text-xs">
            <span className="flex items-center gap-1.5 text-emerald-300">
              <span className="h-2.5 w-2.5 rounded-sm bg-emerald-500" /> Monthly Revenue
            </span>
            <span className="flex items-center gap-1.5 text-rose-300">
              <span className="h-2.5 w-2.5 rounded-sm bg-rose-500/80" /> Monthly Expenses
            </span>
          </div>
        </div>

        <div className="grid grid-cols-6 gap-3 items-end h-52 pt-4">
          {data.revenue_forecast.map((pt) => {
            const revPct = Math.max(4, Math.round((pt.monthly_revenue_usd / maxVal) * 100));
            const expPct = Math.max(4, Math.round((pt.monthly_expenses_usd / maxVal) * 100));
            return (
              <div key={pt.period} className="flex h-full flex-col items-center justify-end gap-2">
                <div className="flex h-40 w-full items-end justify-center gap-1.5">
                  <div
                    title={`Revenue: ${fmtUSD(pt.monthly_revenue_usd)}`}
                    style={{ height: `${revPct}%` }}
                    className="w-5 rounded-t bg-emerald-500 transition-all"
                  />
                  <div
                    title={`Expenses: ${fmtUSD(pt.monthly_expenses_usd)}`}
                    style={{ height: `${expPct}%` }}
                    className="w-5 rounded-t bg-rose-500/80 transition-all"
                  />
                </div>
                <div className="text-center">
                  <div className="text-[11px] font-semibold text-slate-200">{pt.period}</div>
                  <div className="text-[10px] text-slate-400">{pt.customers} cust</div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Forecast Data Table */}
        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-2 pr-4">Milestone</th>
                <th className="py-2 pr-4">Customers</th>
                <th className="py-2 pr-4">Monthly Revenue</th>
                <th className="py-2 pr-4">Monthly Expenses</th>
                <th className="py-2">Net Cashflow</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {data.revenue_forecast.map((pt) => (
                <tr key={pt.period} className="text-slate-200">
                  <td className="py-2 pr-4 font-medium">{pt.period}</td>
                  <td className="py-2 pr-4">{pt.customers.toLocaleString()}</td>
                  <td className="py-2 pr-4 text-emerald-300">{fmtUSD(pt.monthly_revenue_usd)}</td>
                  <td className="py-2 pr-4 text-rose-300">{fmtUSD(pt.monthly_expenses_usd)}</td>
                  <td
                    className={`py-2 font-semibold ${
                      pt.net_cashflow_usd >= 0 ? "text-emerald-400" : "text-amber-300"
                    }`}
                  >
                    {fmtUSD(pt.net_cashflow_usd)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cost Breakdowns */}
      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <h4 className="mb-3 text-sm font-semibold text-white">One-Time Startup Costs</h4>
          <ul className="space-y-2 text-xs">
            {data.startup_costs.map((c, idx) => (
              <li key={idx} className="flex items-center justify-between gap-2 text-slate-300">
                <span>
                  {c.item}{" "}
                  <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-400">
                    {c.category}
                  </span>
                </span>
                <span className="font-semibold text-white">{fmtUSD(c.amount_usd)}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-4">
          <h4 className="mb-3 text-sm font-semibold text-white">Monthly Operating Burn</h4>
          <ul className="space-y-2 text-xs">
            {data.monthly_expenses.map((c, idx) => (
              <li key={idx} className="flex items-center justify-between gap-2 text-slate-300">
                <span>
                  {c.item}{" "}
                  <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-400">
                    {c.category}
                  </span>
                </span>
                <span className="font-semibold text-white">{fmtUSD(c.amount_usd)}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
        <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
          Key Financial Assumptions
        </h4>
        <ul className="list-disc space-y-1 pl-4 text-xs text-slate-300">
          {data.financial_assumptions.map((a, i) => (
            <li key={i}>{a}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
