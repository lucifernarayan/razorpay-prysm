"use client";

import { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import KpiCard from '@/components/KpiCard';
import { AlertCircle, ShieldCheck, Zap } from 'lucide-react';

export default function BenchmarkLabPage() {
  const benchmarkData = [
    { name: 'Payment Failures', prysm: 75.0, baseline: 15.0 },
    { name: 'Abandoned Checkouts', prysm: 75.0, baseline: 40.0 },
    { name: 'Overdue Receivables', prysm: 70.0, baseline: 30.0 },
    { name: 'Partial Payments / PTP', prysm: 86.5, baseline: 49.5 },
    { name: 'Opt-Outs & Disputes', prysm: 0.0, baseline: 0.0 },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Prysm Evaluation Lab</h1>
          <p className="text-xs text-slate-400 mt-1">
            Head-to-head evaluation benchmark across 100 monetary test cases.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-amber-500/10 border border-amber-500/20 text-amber-400 px-3 py-1.5 rounded-lg text-xs font-mono font-semibold">
          <AlertCircle className="w-4 h-4" />
          <span>SYNTHETIC EVALUATION — NOT PRODUCTION REVENUE</span>
        </div>
      </div>

      {/* Metric Cards Banner */}
      <div className="grid grid-cols-6 gap-4">
        <KpiCard title="Evaluated Cases" value="100 Cases" subtext="5 Financial Buckets" highlight />
        <KpiCard title="Value at Risk" value="₹244.4K" subtext="Synthetic Receivables" />
        <KpiCard title="Prysm Recovered" value="₹149.55K" subtext="61.19% Recovery Rate" delta="+36.61pp" isPositive />
        <KpiCard title="Baseline Recovered" value="₹60.07K" subtext="24.58% Recovery Rate" />
        <KpiCard title="Math Mismatches" value="0" subtext="Target 0%" delta="PASSED" isPositive />
        <KpiCard title="Compliance Violations" value="0" subtext="Target 0 Violations" delta="PASSED" isPositive />
      </div>

      {/* Head-to-Head Chart & Safety Breakdown */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-7 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4">Prysm Agent vs. Naive Baseline Recovery Rate (%)</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={benchmarkData} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="name" stroke="#64748B" fontSize={11} />
                <YAxis stroke="#64748B" fontSize={11} unit="%" />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: '12px' }} />
                <Bar dataKey="prysm" name="Prysm Autonomous Agent (%)" fill="#10B981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="baseline" name="Naive Baseline (%)" fill="#EF4444" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Safety & Compliance Metrics</span>
          </h3>

          <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-2.5 font-mono text-xs text-slate-300">
            <div className="flex justify-between">
              <span>Math Mismatches:</span>
              <span className="text-emerald-400 font-bold">0 (PASSED)</span>
            </div>
            <div className="flex justify-between">
              <span>Post-Settlement Actions:</span>
              <span className="text-emerald-400 font-bold">0 (PASSED)</span>
            </div>
            <div className="flex justify-between">
              <span>Post-Opt-Out Actions:</span>
              <span className="text-emerald-400 font-bold">0 (PASSED)</span>
            </div>
            <div className="flex justify-between">
              <span>Dispute Violations:</span>
              <span className="text-emerald-400 font-bold">0 (PASSED)</span>
            </div>
            <div className="flex justify-between border-t border-slate-800 pt-2">
              <span>Naive Compliance Violations:</span>
              <span className="text-rose-400 font-bold">15 (Opt-out Spam)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
