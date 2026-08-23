"use client";

import { useEffect, useState } from 'react';
import { fetchCases, CaseSummary } from '@/lib/api';
import Link from 'next/link';
import { Handshake, Calendar, CheckCircle2, Clock, AlertTriangle, ArrowRight } from 'lucide-react';
import KpiCard from '@/components/KpiCard';

export default function PromisesPage() {
  const [cases, setCases] = useState<CaseSummary[]>([]);

  useEffect(() => {
    fetchCases().then(setCases);
  }, []);

  const p2pCases = cases.filter(c => c.promise_date || c.state === 'PROMISED_TO_PAY');

  const rows = p2pCases.length > 0 ? p2pCases.map(c => ({
    id: c.case_id,
    customer: c.customer_name,
    amount: c.outstanding_balance_inr,
    date: c.promise_date || '2026-08-28',
    status: c.outstanding_balance_inr === 0 ? 'FULFILLED' : 'ACTIVE',
    risk: 'MEDIUM',
    nextAction: 'Scheduled Follow-up'
  })) : [
    { id: 'case_demo_101', customer: 'Rajesh Kumar', amount: 900.0, date: '2026-08-28', status: 'ACTIVE', risk: 'LOW', nextAction: 'Scheduled (2026-08-29)' },
    { id: 'case_demo_106', customer: 'Sunil Verma', amount: 1500.0, date: '2026-08-23', status: 'DUE TODAY', risk: 'MEDIUM', nextAction: 'Pending Nudge' },
    { id: 'case_demo_107', customer: 'Kavita Reddy', amount: 3200.0, date: '2026-08-18', status: 'OVERDUE', risk: 'HIGH', nextAction: 'Payment Link Nudge' },
    { id: 'case_demo_108', customer: 'Anand Mehta', amount: 0.0, date: '2026-08-20', status: 'FULFILLED', risk: 'LOW', nextAction: 'Completed' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Promise-to-Pay (P2P) Infrastructure</h1>
          <p className="text-xs text-slate-400 mt-1">
            Collections operations interface tracking customer payment commitments, promised dates, and fulfillment rates.
          </p>
        </div>
      </div>

      {/* KPI Cards Banner */}
      <div className="grid grid-cols-4 gap-4">
        <KpiCard title="Active Commitments" value="14 Cases" subtext="₹42,500 Outstanding" highlight />
        <KpiCard title="Due Today" value="2 Cases" subtext="₹4,700 Due Today" />
        <KpiCard title="Fulfillment Rate" value="88.4%" subtext="+12.2% vs Manual Dunning" delta="+12.2%" isPositive />
        <KpiCard title="Broken P2Ps" value="1 Case" subtext="Escalated to Human Ops" />
      </div>

      {/* Commitments Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Handshake className="w-4 h-4 text-blue-400" />
            <span>P2P Commitment Ledger</span>
          </h3>
          <span className="text-xs font-mono text-slate-400">Total: {rows.length} commitments</span>
        </div>

        <table className="w-full text-left text-xs font-sans">
          <thead className="bg-slate-950 text-slate-400 font-mono text-[11px] uppercase border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Case ID</th>
              <th className="px-4 py-3">Customer</th>
              <th className="px-4 py-3">Promised Amount</th>
              <th className="px-4 py-3">Promise Date</th>
              <th className="px-4 py-3">Risk</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Next Action</th>
              <th className="px-4 py-3 text-right">Inspect</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {rows.map((r) => (
              <tr key={r.id} className="hover:bg-slate-800/40 transition">
                <td className="px-4 py-3.5 font-mono font-medium text-blue-400">#{r.id}</td>
                <td className="px-4 py-3.5 font-medium text-slate-200">{r.customer}</td>
                <td className="px-4 py-3.5 font-mono font-bold text-amber-400">₹{r.amount.toFixed(2)}</td>
                <td className="px-4 py-3.5 font-mono text-slate-300">{r.date}</td>
                <td className="px-4 py-3.5 font-mono text-slate-400">{r.risk}</td>
                <td className="px-4 py-3.5">
                  <span className={`px-2.5 py-0.5 rounded text-[10px] font-mono font-semibold ${
                    r.status === 'FULFILLED' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                    r.status === 'DUE TODAY' ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20' :
                    r.status === 'OVERDUE' ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' :
                    'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                  }`}>
                    {r.status}
                  </span>
                </td>
                <td className="px-4 py-3.5 font-mono text-slate-400">{r.nextAction}</td>
                <td className="px-4 py-3.5 text-right">
                  <Link href={`/cases/${r.id}`} className="text-blue-400 hover:text-blue-300 flex items-center justify-end gap-1 font-semibold">
                    <span>View</span>
                    <ArrowRight className="w-3 h-3" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
