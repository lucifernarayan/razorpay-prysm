"use client";

import { useEffect, useState } from 'react';
import { fetchDashboardSummary } from '@/lib/api';
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell, Legend 
} from 'recharts';

export default function AnalyticsPage() {
  const bucketData = [
    { name: 'Payment Failures', atRisk: 45000, recovered: 33750, baseline: 6750 },
    { name: 'Abandoned Checkouts', atRisk: 38000, recovered: 28500, baseline: 15200 },
    { name: 'Overdue Receivables', atRisk: 100000, recovered: 70000, baseline: 30000 },
    { name: 'Partial / PTP', atRisk: 16400, recovered: 14185, baseline: 8120 },
    { name: 'Opt-Outs & Disputes', atRisk: 45000, recovered: 0, baseline: 0 },
  ];

  const channelData = [
    { name: 'WhatsApp Soft Helpful', value: 35, color: '#10B981' },
    { name: 'WhatsApp Urgent Direct', value: 22, color: '#3B82F6' },
    { name: 'Email Formal Notice', value: 18, color: '#8B5CF6' },
    { name: 'Silent Retry Only', value: 15, color: '#64748B' },
    { name: 'Human Phone Escalation', value: 10, color: '#F59E0B' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Revenue Recovery Analytics</h1>
          <p className="text-xs text-slate-400 mt-1">
            Cohort analytics, recovery funnel conversion, and outreach channel effectiveness.
          </p>
        </div>

        <div className="text-[11px] font-mono font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20 px-3 py-1 rounded-lg">
          SYNTHETIC EVALUATION DATA
        </div>
      </div>

      {/* Grid: Bar Chart + Channel Pie Chart */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-7 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4">Revenue at Risk vs. Recovered per Bucket</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={bucketData} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="name" stroke="#64748B" fontSize={11} />
                <YAxis stroke="#64748B" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: '12px' }} />
                <Bar dataKey="atRisk" name="At Risk (₹)" fill="#475569" radius={[4, 4, 0, 0]} />
                <Bar dataKey="recovered" name="Prysm Recovered (₹)" fill="#10B981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="baseline" name="Baseline Recovered (₹)" fill="#EF4444" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4">Outreach Channel & Tone Distribution</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={channelData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                  {channelData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', fontSize: '12px' }} />
                <Legend wrapperStyle={{ fontSize: '11px', color: '#94A3B8' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
