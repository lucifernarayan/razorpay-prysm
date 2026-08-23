"use client";

import { ShieldCheck, Lock, CheckCircle2, ArrowRight, Server, FileText, Bot } from 'lucide-react';

export default function WhyPrysmPage() {
  const pillars = [
    {
      num: "01",
      title: "LLM is Not the Financial Authority",
      desc: "The AI model proposes actions, classifies natural language intent, and evaluates risk. The deterministic ledger independently computes exact monetary truth."
    },
    {
      num: "02",
      title: "Every Rupee is Deterministic (Paise Precision)",
      desc: "All money is represented strictly as 64-bit integer paise (₹1 = 100 paise). Floating-point currency arithmetic is strictly forbidden across all schemas."
    },
    {
      num: "03",
      title: "Every Side-Effect is Governed",
      desc: "Before any Razorpay Payment Link or outreach is dispatched, the action MUST pass Math Guard verification, State Machine DAG validation, and Action Safety Gate idempotency checks."
    },
    {
      num: "04",
      title: "Disputes & Opt-Outs Freeze Recovery Immediately",
      desc: "Prysm will never spam a dissatisfied or opting-out customer. Customer disputes immediately halt automated recovery and log an operational escalation."
    },
    {
      num: "05",
      title: "Everything is Reconstructable & Auditable",
      desc: "An append-only SQLite event sub-ledger logs every state transition, webhook event, and tool decision with cryptographic payload signatures."
    },
    {
      num: "06",
      title: "Agentic ≠ Uncontrolled",
      desc: "Prysm gives the AI autonomy over reasoning, not authority over money."
    }
  ];

  return (
    <div className="space-y-8 max-w-5xl mx-auto py-4">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-blue-950 via-slate-900 to-slate-900 p-8 rounded-2xl border border-blue-500/30 shadow-2xl">
        <span className="bg-blue-500/10 text-blue-400 border border-blue-500/20 px-3 py-1 rounded text-xs font-mono font-bold uppercase tracking-wider">
          Trust Architecture & Product Thesis
        </span>
        <h1 className="text-3xl font-extrabold text-slate-100 mt-3 tracking-tight">
          Why Razorpay Prysm?
        </h1>
        <p className="text-sm text-slate-300 mt-2 leading-relaxed max-w-3xl">
          Traditional recovery systems rely on brittle, static dunning rules. Generic LLM wrappers hallucinate balances and spam customers. Prysm combines dynamic AI decision autonomy with uncompromised deterministic financial authority.
        </p>
      </div>

      {/* Key Principle Statement */}
      <div className="bg-emerald-950/40 border border-emerald-500/30 p-6 rounded-xl text-center space-y-2">
        <h2 className="text-xl font-bold text-emerald-400 font-mono">
          &quot;Prysm gives the AI autonomy over reasoning, not authority over money.&quot;
        </h2>
        <p className="text-xs text-slate-300">
          The LLM decides what intervention makes sense. Deterministic systems decide what money is owed, whether action is allowed, and what amount may be requested.
        </p>
      </div>

      {/* 6 Core Pillars Grid */}
      <div className="grid grid-cols-2 gap-6">
        {pillars.map((p) => (
          <div key={p.num} className="bg-slate-900 border border-slate-800 p-6 rounded-xl space-y-2 hover:border-slate-700 transition">
            <span className="text-xs font-mono font-bold text-blue-400">{p.num}</span>
            <h3 className="text-base font-bold text-slate-100">{p.title}</h3>
            <p className="text-xs text-slate-400 leading-relaxed">{p.desc}</p>
          </div>
        ))}
      </div>

      {/* Visual Comparison: Traditional AI vs Prysm Operational Agent */}
      <div className="bg-slate-900 border border-slate-800 p-6 rounded-2xl space-y-6">
        <h2 className="text-lg font-bold text-slate-100 text-center">Traditional Chatbot vs. Prysm Revenue Recovery Engine</h2>

        <div className="grid grid-cols-2 gap-6 text-xs">
          <div className="bg-slate-950 p-5 rounded-xl border border-rose-500/20 space-y-3">
            <span className="text-rose-400 font-bold uppercase font-mono tracking-wider block">Traditional Conversational AI Wrapper</span>
            <div className="space-y-2 text-slate-400 font-mono">
              <p>User Prompt $\rightarrow$ LLM Output $\rightarrow$ Done</p>
              <p className="text-rose-400">✖ Hallucinates monetary amounts & discounts</p>
              <p className="text-rose-400">✖ Accepts unverified customer payment claims</p>
              <p className="text-rose-400">✖ Spams disputed or opted-out customers</p>
              <p className="text-rose-400">✖ No idempotency or state lock protections</p>
            </div>
          </div>

          <div className="bg-slate-950 p-5 rounded-xl border border-emerald-500/30 space-y-3">
            <span className="text-emerald-400 font-bold uppercase font-mono tracking-wider block">Razorpay Prysm Operational Control Plane</span>
            <div className="space-y-2 text-slate-300 font-mono">
              <p>Event $\rightarrow$ Observe $\rightarrow$ Verify $\rightarrow$ Reason $\rightarrow$ Govern $\rightarrow$ Act $\rightarrow$ Replan</p>
              <p className="text-emerald-400">✔ Deterministic Math Guard (Paise Precision)</p>
              <p className="text-emerald-400">✔ Ledger Truth separated from customer claims</p>
              <p className="text-emerald-400">✔ Action Safety Gate halts disputes & opt-outs</p>
              <p className="text-emerald-400">✔ DB-level idempotency locks `(case, attempt, action)`</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
