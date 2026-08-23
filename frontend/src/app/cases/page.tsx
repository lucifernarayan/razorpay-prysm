"use client";

import { useEffect, useState } from 'react';
import { fetchCases, CaseSummary } from '@/lib/api';
import Link from 'next/link';
import { Search, Filter, ArrowRight, ShieldAlert, CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';

export default function CasesPage() {
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [filterState, setFilterState] = useState<string>('ALL');
  const [search, setSearch] = useState<string>('');

  useEffect(() => {
    fetchCases().then(setCases);
  }, []);

  const filtered = cases.filter(c => {
    const matchState = filterState === 'ALL' || c.state === filterState;
    const matchSearch = search === '' || 
      c.case_id.toLowerCase().includes(search.toLowerCase()) ||
      c.customer_name.toLowerCase().includes(search.toLowerCase()) ||
      c.order_id.toLowerCase().includes(search.toLowerCase());
    return matchState && matchSearch;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Recovery Cases Operations</h1>
          <p className="text-xs text-slate-400 mt-1">
            Filter, inspect, and manage active recovery cases governed by Prysm Action Gate.
          </p>
        </div>
        <div className="text-xs font-mono text-slate-400 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg">
          Showing <span className="text-slate-100 font-bold">{filtered.length}</span> of {cases.length} cases
        </div>
      </div>

      {/* Filter & Search Bar */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center justify-between gap-4">
        {/* Search */}
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by case ID, customer name, order ID..."
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500"
          />
        </div>

        {/* State Filter Buttons */}
        <div className="flex items-center gap-1.5 overflow-x-auto text-xs">
          {['ALL', 'OPEN', 'PARTIAL', 'PROMISED_TO_PAY', 'DISPUTED', 'SETTLED', 'TERMINATED_BY_USER'].map((st) => (
            <button
              key={st}
              onClick={() => setFilterState(st)}
              className={`px-3 py-1.5 rounded-lg font-mono text-[11px] font-semibold transition ${
                filterState === st 
                  ? 'bg-blue-600 text-white shadow-sm' 
                  : 'bg-slate-800/80 text-slate-400 hover:text-slate-200 hover:bg-slate-800'
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* Cases Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <table className="w-full text-left text-xs font-sans">
          <thead className="bg-slate-950 text-slate-400 font-mono text-[11px] uppercase border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Case ID</th>
              <th className="px-4 py-3">Customer</th>
              <th className="px-4 py-3">Order Total</th>
              <th className="px-4 py-3">Verified Paid</th>
              <th className="px-4 py-3">Outstanding</th>
              <th className="px-4 py-3">State</th>
              <th className="px-4 py-3">Attempts</th>
              <th className="px-4 py-3">Promise Date</th>
              <th className="px-4 py-3 text-right">Inspect Detail</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {filtered.map((c) => (
              <tr key={c.case_id} className="hover:bg-slate-800/40 transition">
                <td className="px-4 py-3.5 font-mono font-medium text-blue-400">#{c.case_id}</td>
                <td className="px-4 py-3.5 font-medium text-slate-200">
                  <div>{c.customer_name}</div>
                  <span className="text-[10px] text-slate-500 font-mono">{c.customer_phone}</span>
                </td>
                <td className="px-4 py-3.5 font-mono">₹{c.expected_amount_inr.toFixed(2)}</td>
                <td className="px-4 py-3.5 font-mono text-emerald-400">₹{c.verified_paid_inr.toFixed(2)}</td>
                <td className="px-4 py-3.5 font-mono text-amber-400">₹{c.outstanding_balance_inr.toFixed(2)}</td>
                <td className="px-4 py-3.5">
                  <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded text-[10px] font-mono font-semibold ${
                    c.state === 'SETTLED' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                    c.state === 'DISPUTED' ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' :
                    c.state === 'TERMINATED_BY_USER' ? 'bg-slate-800 text-slate-400 border border-slate-700' :
                    'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                  }`}>
                    {c.state === 'SETTLED' && <CheckCircle2 className="w-3 h-3 text-emerald-400" />}
                    {c.state === 'DISPUTED' && <AlertTriangle className="w-3 h-3 text-rose-400" />}
                    {c.state === 'TERMINATED_BY_USER' && <XCircle className="w-3 h-3 text-slate-400" />}
                    {c.state}
                  </span>
                </td>
                <td className="px-4 py-3.5 font-mono text-slate-400">{c.attempt_count}/3</td>
                <td className="px-4 py-3.5 font-mono text-slate-400">{c.promise_date || '—'}</td>
                <td className="px-4 py-3.5 text-right">
                  <Link
                    href={`/cases/${c.case_id}`}
                    className="inline-flex items-center gap-1 bg-blue-600/10 hover:bg-blue-600/20 text-blue-400 border border-blue-500/20 px-3 py-1 rounded-lg text-xs font-semibold transition"
                  >
                    <span>Inspect</span>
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
