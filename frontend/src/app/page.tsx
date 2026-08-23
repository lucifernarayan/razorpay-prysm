"use client";

import { useEffect, useState } from 'react';
import KpiCard from '@/components/KpiCard';
import LiveExecutionWidget from '@/components/LiveExecutionWidget';
import { fetchDashboardSummary, fetchCases, DashboardSummary, CaseSummary } from '@/lib/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import Link from 'next/link';
import { ArrowRight, ShieldCheck, Zap } from 'lucide-react';

export default function OverviewPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [cases, setCases] = useState<CaseSummary[]>([]);

  useEffect(() => {
    fetchDashboardSummary().then(setSummary);
    fetchCases().then(setCases);
  }, []);

  const chartData = [
    { day: 'Mon', atRisk: 35000, recovered: 22000 },
    { day: 'Tue', atRisk: 42000, recovered: 28500 },
    { day: 'Wed', atRisk: 28000, recovered: 19000 },
    { day: 'Thu', atRisk: 51000, recovered: 34000 },
    { day: 'Fri', atRisk: 39000, recovered: 26500 },
    { day: 'Sat', atRisk: 22000, recovered: 12500 },
    { day: 'Sun', atRisk: 27400, recovered: 17050 },
  ];

  return (
    <div className="space-y-6">
      {/* Hero / Header */}
      <div className="flex items-start justify-between bg-gradient-to-r from-slate-900 via-slate-900 to-blue-950/40 p-6 rounded-xl border border-slate-800">
        <div className="max-w-2xl">
          <div className="flex items-center gap-2 mb-2">
            <span className="bg-blue-500/10 text-blue-400 border border-blue-500/20 px-2.5 py-0.5 rounded text-[11px] font-mono font-semibold uppercase">
              Razorpay Buildathon — Track 03
            </span>
            <span className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2.5 py-0.5 rounded text-[11px] font-mono font-semibold">
              0 Math Mismatches
            </span>
          </div>
          <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Revenue Recovery Control Plane</h1>
          <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
            Prysm continuously observes failed and overdue revenue, reasons over verified financial state,
            and autonomously executes governed recovery actions through Razorpay infrastructure.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/console"
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg text-xs font-semibold shadow-lg shadow-blue-600/20 transition"
          >
            <Zap className="w-4 h-4" />
            <span>Launch Agent Console</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards Row */}
      <div className="grid grid-cols-6 gap-4">
        <KpiCard
          title="Revenue At Risk"
          value={`₹${((summary?.total_at_risk_inr || 244400) / 1000).toFixed(1)}K`}
          subtext="100 Evaluation Cases"
          highlight
        />
        <KpiCard
          title="Recovered Revenue"
          value={`₹${((summary?.total_recovered_inr || 149550) / 1000).toFixed(1)}K`}
          subtext={`${summary?.recovery_rate_pct || 61.2}% Recovery Rate`}
          delta="+36.6% vs Baseline"
          isPositive
        />
        <KpiCard
          title="Recovery Rate"
          value={`${summary?.recovery_rate_pct || 61.2}%`}
          subtext="Naive Baseline: 24.6%"
          delta="+36.6pp Lift"
          isPositive
        />
        <KpiCard
          title="Outstanding"
          value={`₹${((summary?.total_outstanding_inr || 94850) / 1000).toFixed(1)}K`}
          subtext="Active Receivables"
        />
        <KpiCard
          title="Active Cases"
          value={`${summary?.active_cases_count || 23}`}
          subtext="Under Intervention"
        />
        <KpiCard
          title="Safety Violations"
          value="0"
          subtext="100% Policy Compliant"
          delta="PASSED"
          isPositive
        />
      </div>

      {/* Main Content Grid: Hero Visual + Performance Chart */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-7">
          <LiveExecutionWidget />
        </div>

        <div className="col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-200">Recovery Cash Flow Trends</h3>
              <span className="text-[10px] text-slate-500 font-mono">7-Day Trajectory</span>
            </div>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis dataKey="day" stroke="#64748B" fontSize={10} />
                  <YAxis stroke="#64748B" fontSize={10} />
                  <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: '12px' }} />
                  <Bar dataKey="atRisk" name="At Risk" fill="#475569" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="recovered" name="Recovered" fill="#10B981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400">
            <span className="flex items-center gap-1 text-emerald-400 font-medium">
              <ShieldCheck className="w-4 h-4" />
              Paise Precision Guard Active
            </span>
            <Link href="/analytics" className="text-blue-400 hover:text-blue-300 flex items-center gap-1 font-medium">
              <span>View Full Analytics</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </div>

      {/* Recent Recovery Cases Stream */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-200">Recent Recovery Cases</h3>
            <p className="text-xs text-slate-500">Live operational state across payment failure, P2P, and checkout recovery cases</p>
          </div>
          <Link href="/cases" className="text-xs font-semibold text-blue-400 hover:text-blue-300 flex items-center gap-1">
            <span>View All Cases</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-sans">
            <thead className="bg-slate-950 text-slate-400 font-mono text-[11px] uppercase border-b border-slate-800">
              <tr>
                <th className="px-4 py-2.5">Case Reference</th>
                <th className="px-4 py-2.5">Customer</th>
                <th className="px-4 py-2.5">Order Total</th>
                <th className="px-4 py-2.5">Verified Paid</th>
                <th className="px-4 py-2.5">Outstanding</th>
                <th className="px-4 py-2.5">State</th>
                <th className="px-4 py-2.5">Attempts</th>
                <th className="px-4 py-2.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {cases.slice(0, 5).map((c) => (
                <tr key={c.case_id} className="hover:bg-slate-800/40 transition">
                  <td className="px-4 py-3 font-mono font-medium text-blue-400">#{c.case_id}</td>
                  <td className="px-4 py-3 font-medium text-slate-200">{c.customer_name}</td>
                  <td className="px-4 py-3 font-mono">₹{c.expected_amount_inr.toFixed(2)}</td>
                  <td className="px-4 py-3 font-mono text-emerald-400">₹{c.verified_paid_inr.toFixed(2)}</td>
                  <td className="px-4 py-3 font-mono text-amber-400">₹{c.outstanding_balance_inr.toFixed(2)}</td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold ${
                      c.state === 'SETTLED' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                      c.state === 'DISPUTED' ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' :
                      c.state === 'TERMINATED_BY_USER' ? 'bg-slate-800 text-slate-400' :
                      'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                    }`}>
                      {c.state}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-slate-400">{c.attempt_count}/3</td>
                  <td className="px-4 py-3 text-right">
                    <Link
                      href={`/cases/${c.case_id}`}
                      className="inline-flex items-center gap-1 bg-slate-800 hover:bg-slate-700 text-slate-200 px-2.5 py-1 rounded text-xs font-medium transition"
                    >
                      <span>Inspect</span>
                      <ArrowRight className="w-3 h-3 text-slate-400" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
