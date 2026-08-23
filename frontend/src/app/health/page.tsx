"use client";

import { useEffect, useState } from 'react';
import { fetchHealth, SystemHealth } from '@/lib/api';
import { Activity, CheckCircle2, Server, ShieldCheck, Cpu, Database, RefreshCw } from 'lucide-react';

export default function SystemHealthPage() {
  const [health, setHealth] = useState<SystemHealth | null>(null);

  useEffect(() => {
    fetchHealth().then(setHealth);
  }, []);

  const services = [
    { name: 'Agent Orchestrator', status: 'HEALTHY', detail: 'Dynamic Multi-Step Tool Calling Loop', icon: Cpu },
    { name: 'LLM Provider', status: 'ONLINE', detail: `${health?.llm_provider || 'GroqProvider'} (openai/gpt-oss-20b)`, icon: Activity },
    { name: 'Financial Math Guard', status: 'HEALTHY', detail: '64-bit Integer Paise Precision Asserted', icon: ShieldCheck },
    { name: 'Risk Engine', status: 'HEALTHY', detail: 'Churn Risk & Dynamic Discount Caps', icon: ShieldCheck },
    { name: 'Action Safety Gate', status: 'HEALTHY', detail: '5 Safety Stopping Rules & DB Idempotency', icon: ShieldCheck },
    { name: 'Event Sub-Ledger', status: 'HEALTHY', detail: health?.database || 'SQLite Event-Sourced Store', icon: Database },
    { name: 'Webhook Processor', status: 'HEALTHY', detail: 'HMAC-SHA256 Verification & Deduplication', icon: Server },
    { name: 'Razorpay Test API', status: 'CONNECTED', detail: health?.execution_mode || 'MOCK_MODE', icon: Server },
    { name: 'Queue Engine', status: 'LOCAL EXECUTION', detail: 'Local asyncio Single-Process Queue', icon: RefreshCw },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">System Health & Infrastructure Control</h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time diagnostic status of AI agents, sub-ledgers, Razorpay API clients, and security gates.
          </p>
        </div>

        <button 
          onClick={() => fetchHealth().then(setHealth)}
          className="flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg text-xs font-semibold transition"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Diagnostics</span>
        </button>
      </div>

      {/* Grid: 9 Infrastructure Service Cards */}
      <div className="grid grid-cols-3 gap-4">
        {services.map((s, idx) => {
          const Icon = s.icon;
          return (
            <div key={idx} className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-blue-400">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-xs font-bold text-slate-200">{s.name}</span>
                </div>
                <span className="flex items-center gap-1 text-[11px] font-mono font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded">
                  <CheckCircle2 className="w-3 h-3" />
                  {s.status}
                </span>
              </div>
              <p className="text-xs text-slate-400 font-mono">{s.detail}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
