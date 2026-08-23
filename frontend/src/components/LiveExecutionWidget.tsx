"use client";

import { CheckCircle2, ArrowRight, ShieldCheck, Play } from 'lucide-react';
import { useState } from 'react';

export default function LiveExecutionWidget() {
  const [isRunning, setIsRunning] = useState(false);

  const handleSimulate = () => {
    setIsRunning(true);
    setTimeout(() => setIsRunning(false), 2000);
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-2xl relative overflow-hidden font-sans">
      {/* Top Bar */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-blue-500 animate-ping" />
          <span className="text-xs font-bold text-slate-200 uppercase tracking-wider">LIVE AGENT EXECUTION</span>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleSimulate}
            className="flex items-center gap-1.5 bg-blue-600 hover:bg-blue-500 text-white px-2.5 py-1 rounded text-xs font-medium transition"
          >
            <Play className="w-3 h-3 fill-current" />
            <span>Run Scenario</span>
          </button>
          <span className="text-[11px] font-mono bg-blue-500/10 text-blue-400 border border-blue-500/20 px-2 py-0.5 rounded">
            Case #PRYSM-00142
          </span>
        </div>
      </div>

      {/* Case Details Summary */}
      <div className="grid grid-cols-4 gap-3 bg-slate-950/60 p-3 rounded-lg border border-slate-800/80 mb-4 text-xs font-mono">
        <div>
          <span className="text-slate-500 block text-[10px]">Customer</span>
          <span className="text-slate-200 font-semibold">Rajesh Kumar</span>
        </div>
        <div>
          <span className="text-slate-500 block text-[10px]">Amount at Risk</span>
          <span className="text-slate-200 font-semibold">₹1,200.00</span>
        </div>
        <div>
          <span className="text-slate-500 block text-[10px]">Verified Paid</span>
          <span className="text-emerald-400 font-semibold">₹300.00</span>
        </div>
        <div>
          <span className="text-slate-500 block text-[10px]">Outstanding</span>
          <span className="text-amber-400 font-semibold">₹900.00</span>
        </div>
      </div>

      {/* Step Execution Chain */}
      <div className="space-y-2 mb-4 font-mono text-xs">
        <div className="flex items-center justify-between text-slate-300">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>inspect_case</span>
          </span>
          <span className="text-slate-500 text-[10px]">124ms</span>
        </div>

        <div className="flex items-center justify-between text-slate-300">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>query_ledger</span>
          </span>
          <span className="text-slate-500 text-[10px]">81ms</span>
        </div>

        <div className="flex items-center justify-between text-slate-300">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>calculate_math_guard</span>
          </span>
          <span className="text-slate-500 text-[10px]">12ms</span>
        </div>

        <div className="flex items-center justify-between text-slate-300">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>assess_risk_profile</span>
          </span>
          <span className="text-slate-500 text-[10px]">106ms</span>
        </div>

        <div className="flex items-center justify-between text-slate-300">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>check_action_gate</span>
          </span>
          <span className="text-slate-500 text-[10px]">18ms</span>
        </div>
      </div>

      {/* Agent Reasoning Box */}
      <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-xs font-sans text-slate-300 mb-4">
        <span className="text-blue-400 font-mono text-[10px] uppercase font-bold tracking-wider block mb-1">
          ◉ Agent Operational Reasoning
        </span>
        <p className="italic text-slate-400">
          &quot;Customer partially paid ₹300. Promise-to-pay commitment detected for Friday. No active dispute or opt-out. Remaining balance ₹900 authorized for recovery link.&quot;
        </p>
      </div>

      {/* Action Decision & Financial Verification Footer */}
      <div className="flex items-center justify-between bg-blue-950/40 border border-blue-500/30 p-3 rounded-lg">
        <div className="flex items-center gap-2 text-xs font-mono font-bold text-blue-300">
          <ArrowRight className="w-4 h-4 text-blue-400 animate-pulse" />
          <span>dispatch_payment_link (90000 paise)</span>
        </div>

        <div className="flex items-center gap-3 text-[11px] font-mono text-emerald-400">
          <span className="flex items-center gap-1">
            <ShieldCheck className="w-3.5 h-3.5" />
            Math Guard ✓
          </span>
          <span>Policy ✓</span>
          <span>Idempotency ✓</span>
        </div>
      </div>
    </div>
  );
}
