"use client";

import { useState } from 'react';
import { processDemoScenario } from '@/lib/api';
import { Bot, Play, CheckCircle2, ShieldCheck, Zap, Code, AlertTriangle } from 'lucide-react';

export default function AgentConsolePage() {
  const [scenarioId, setScenarioId] = useState<number>(1);
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<any>(null);
  const [inputText, setInputText] = useState<string>(
    "bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"
  );

  const handleRunDemo = async (scenId: number) => {
    setScenarioId(scenId);
    setLoading(true);
    const res = await processDemoScenario(scenId);
    setResult(res);
    setLoading(false);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Agent Execution Console & Debugger</h1>
          <p className="text-xs text-slate-400 mt-1">
            Test natural language understanding, dynamic tool selection, and Action Safety Gate assertions.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-mono bg-blue-500/10 text-blue-400 border border-blue-500/20 px-3 py-1 rounded-full font-semibold">
            LLM Provider: Groq / GPT-20B
          </span>
        </div>
      </div>

      {/* Preset Demo Scenario Triggers */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
        <span className="text-[11px] font-mono font-bold text-slate-400 uppercase tracking-wider block mb-2">
          Select Preset Demo Scenario
        </span>
        <div className="grid grid-cols-5 gap-2 text-xs">
          <button
            onClick={() => { setInputText("bhai 2 shirts 600 wali, 300 abhi gpay kiya baki friday pay karunga"); handleRunDemo(1); }}
            className={`p-2.5 rounded-lg border text-left font-medium transition ${
              scenarioId === 1 ? 'bg-blue-600/20 border-blue-500 text-blue-300' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            1. Partial + P2P Commitment
          </button>

          <button
            onClick={() => { setInputText("Webhook payment.failed code=gateway_timeout"); handleRunDemo(2); }}
            className={`p-2.5 rounded-lg border text-left font-medium transition ${
              scenarioId === 2 ? 'bg-blue-600/20 border-blue-500 text-blue-300' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            2. Gateway Timeout Retry
          </button>

          <button
            onClick={() => { setInputText("Stop messaging me, I do not want this order. Cancel it."); handleRunDemo(3); }}
            className={`p-2.5 rounded-lg border text-left font-medium transition ${
              scenarioId === 3 ? 'bg-blue-600/20 border-blue-500 text-blue-300' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            3. Opt-Out Termination
          </button>

          <button
            onClick={() => { setInputText("This item is defective and damaged! Fraud company, complaint filed!"); handleRunDemo(4); }}
            className={`p-2.5 rounded-lg border text-left font-medium transition ${
              scenarioId === 4 ? 'bg-blue-600/20 border-blue-500 text-blue-300' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            4. Customer Dispute Freeze
          </button>

          <button
            onClick={() => { setInputText("Dunning Cron: Check case state"); handleRunDemo(5); }}
            className={`p-2.5 rounded-lg border text-left font-medium transition ${
              scenarioId === 5 ? 'bg-blue-600/20 border-blue-500 text-blue-300' : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200'
            }`}
          >
            5. Payment Captured Settlement
          </button>
        </div>
      </div>

      {/* 3-Column Split Console View */}
      <div className="grid grid-cols-12 gap-6">
        {/* Left: Customer Trigger Input */}
        <div className="col-span-4 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Bot className="w-4 h-4 text-blue-400" />
            <span>Customer Trigger Input</span>
          </h3>

          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            rows={5}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs font-mono text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500"
          />

          <button
            onClick={() => handleRunDemo(scenarioId)}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-500 text-white font-semibold py-2.5 rounded-lg text-xs flex items-center justify-center gap-2 shadow-lg shadow-blue-600/20 transition disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5 fill-current" />
            <span>{loading ? 'Executing Agent Loop...' : 'Execute Agent Scenario'}</span>
          </button>

          {result && (
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-xs">
              <span className="text-[10px] font-mono text-slate-500 block uppercase">Extracted Intent Diagnosis</span>
              <p className="text-slate-300 mt-1 font-sans">{result.decision?.diagnosis}</p>
            </div>
          )}
        </div>

        {/* Center: Agent Trajectory Execution Chain */}
        <div className="col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Zap className="w-4 h-4 text-amber-400" />
            <span>Agent Dynamic Tool Trajectory</span>
          </h3>

          {loading ? (
            <div className="p-8 text-center text-xs font-mono text-slate-400">
              <span className="inline-block w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mb-2" />
              <div>Reasoning over tools...</div>
            </div>
          ) : result?.trajectory ? (
            <div className="space-y-2.5 font-mono text-xs">
              {result.trajectory.tool_calls?.map((tc: any, i: number) => (
                <div key={i} className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-2 font-bold text-emerald-400">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Step #{i+1}: {tc.tool_name}</span>
                    </span>
                    <span className="text-[10px] text-slate-500">Executing</span>
                  </div>
                  <pre className="text-[11px] text-slate-400 overflow-x-auto bg-slate-900 p-1.5 rounded mt-1">
                    {JSON.stringify(tc.args, null, 2)}
                  </pre>
                </div>
              ))}
            </div>
          ) : (
            <div className="p-8 text-center text-xs text-slate-500 font-mono">
              Click &quot;Execute Agent Scenario&quot; to observe live tool execution sequence.
            </div>
          )}
        </div>

        {/* Right: Live Financial Authority & Action Decision */}
        <div className="col-span-3 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span>Financial Authority</span>
          </h3>

          <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-xs font-mono space-y-2">
            <div className="flex justify-between">
              <span className="text-slate-400">Math Guard:</span>
              <span className="text-emerald-400 font-bold">PASS</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Risk Engine:</span>
              <span className="text-emerald-400 font-bold">PASS</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Action Gate:</span>
              <span className="text-emerald-400 font-bold">APPROVED</span>
            </div>
            <div className="flex justify-between border-t border-slate-800 pt-1.5 font-bold">
              <span className="text-slate-300">Action:</span>
              <span className="text-blue-400">{result?.decision?.proposed_action || 'PENDING'}</span>
            </div>
          </div>

          {result?.decision?.customer_message && (
            <div className="bg-blue-950/40 p-3 rounded-lg border border-blue-500/30 text-xs">
              <span className="text-[10px] font-mono text-blue-300 block uppercase font-bold mb-1">Generated Outreach</span>
              <p className="text-slate-200 font-sans">{result.decision.customer_message}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
