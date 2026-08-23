"use client";

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { fetchCaseDetail } from '@/lib/api';
import Link from 'next/link';
import { 
  ArrowLeft, 
  ShieldCheck, 
  CheckCircle2, 
  AlertTriangle, 
  Clock, 
  Bot, 
  FileText, 
  CreditCard,
  Lock,
  DollarSign
} from 'lucide-react';

export default function CaseIntelligencePage() {
  const params = useParams();
  const caseId = (params?.id as string) || 'case_demo_101';
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    fetchCaseDetail(caseId).then(setData);
  }, [caseId]);

  if (!data) {
    return (
      <div className="p-12 text-center text-slate-400 font-mono text-xs">
        Loading Case Intelligence Snapshot #{caseId}...
      </div>
    );
  }

  const { case: c, reconciliation, events } = data;

  return (
    <div className="space-y-6">
      {/* Back Button & Case Reference Banner */}
      <div className="flex items-center justify-between">
        <Link href="/cases" className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition">
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Recovery Cases</span>
        </Link>
        <span className="text-xs font-mono text-slate-500">Case ID: {c.id}</span>
      </div>

      {/* Header Summary Cards */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-4">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold text-slate-100 font-mono">#PRYSM-{c.id}</h1>
              <span className={`px-2.5 py-0.5 rounded text-xs font-mono font-semibold ${
                c.state === 'SETTLED' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' :
                c.state === 'DISPUTED' ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20' :
                c.state === 'TERMINATED_BY_USER' ? 'bg-slate-800 text-slate-400' :
                'bg-blue-500/10 text-blue-400 border border-blue-500/20'
              }`}>
                {c.state}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1">Customer: <span className="text-slate-200 font-medium">{c.customer_name}</span> ({c.customer_phone})</p>
          </div>

          <div className="flex items-center gap-4 text-right">
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-mono block">Order Value</span>
              <span className="text-lg font-bold text-slate-200 font-mono">₹{(c.expected_amount_paise / 100).toFixed(2)}</span>
            </div>
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-mono block">Verified Paid</span>
              <span className="text-lg font-bold text-emerald-400 font-mono">₹{(c.verified_paid_paise / 100).toFixed(2)}</span>
            </div>
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-mono block">Outstanding</span>
              <span className="text-lg font-bold text-amber-400 font-mono">₹{(c.outstanding_balance_paise / 100).toFixed(2)}</span>
            </div>
          </div>
        </div>

        {/* Critical Differentiator: Customer Claim vs Ledger Truth */}
        <div className="grid grid-cols-2 gap-4 bg-slate-950 p-4 rounded-xl border border-slate-800">
          <div className="border-r border-slate-800/80 pr-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-amber-400 mb-1.5">
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>UNVERIFIED CUSTOMER CLAIM</span>
            </div>
            <p className="text-xs text-slate-300 italic">
              &quot;Bhai maine 300 pay kar diya hai already, baaki Friday ko kar dunga.&quot;
            </p>
            <div className="mt-2 text-[11px] font-mono text-slate-500">
              Claimed Payment: ₹300.00 | Status: <span className="text-amber-400">UNVERIFIED BY WEBHOOK</span>
            </div>
          </div>

          <div className="pl-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-emerald-400 mb-1.5">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>DETERMINISTIC LEDGER TRUTH</span>
            </div>
            <p className="text-xs text-slate-300 font-mono">
              Expected Total: ₹{(c.expected_amount_paise / 100).toFixed(2)} | Verified Paid: ₹{(c.verified_paid_paise / 100).toFixed(2)}
            </p>
            <div className="mt-2 text-[11px] font-mono text-emerald-400 font-bold">
              OUTSTANDING BALANCE: ₹{(c.outstanding_balance_paise / 100).toFixed(2)} (Paise Guard Asserted)
            </div>
          </div>
        </div>
      </div>

      {/* Grid: Agent Activity Timeline + Financial Reconciliation */}
      <div className="grid grid-cols-12 gap-6">
        {/* Left: Vertical Agent Activity Timeline */}
        <div className="col-span-7 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-bold text-slate-200 mb-4 flex items-center gap-2">
            <Bot className="w-4 h-4 text-blue-400" />
            <span>Agent Activity Timeline & Trajectory</span>
          </h3>

          <div className="space-y-4 font-mono text-xs relative pl-4 border-l-2 border-slate-800">
            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-blue-500 absolute -left-[21px] top-1" />
              <div className="text-slate-400 text-[10px]">20:14:02 UTC</div>
              <div className="font-bold text-slate-200">TRIGGER: Case Ingested</div>
              <p className="text-slate-400 font-sans text-xs mt-0.5">Unstructured customer message received via WhatsApp channel.</p>
            </div>

            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 absolute -left-[21px] top-1" />
              <div className="text-slate-400 text-[10px]">20:14:03 UTC</div>
              <div className="font-bold text-emerald-400">OBSERVE: inspect_case</div>
              <p className="text-slate-400 font-sans text-xs mt-0.5">Fetched event history and state snapshot from disk.</p>
            </div>

            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 absolute -left-[21px] top-1" />
              <div className="text-slate-400 text-[10px]">20:14:04 UTC</div>
              <div className="font-bold text-emerald-400">VERIFY: calculate_math_guard</div>
              <div className="bg-slate-950 p-2 rounded border border-slate-800 mt-1 text-[11px]">
                Expected: ₹{(c.expected_amount_paise / 100).toFixed(2)} | Paid: ₹{(c.verified_paid_paise / 100).toFixed(2)} | Outstanding: ₹{(c.outstanding_balance_paise / 100).toFixed(2)}
              </div>
            </div>

            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 absolute -left-[21px] top-1" />
              <div className="text-slate-400 text-[10px]">20:14:05 UTC</div>
              <div className="font-bold text-emerald-400">GOVERN: check_action_gate</div>
              <p className="text-slate-300 font-sans text-xs mt-0.5">
                <span className="text-emerald-400 font-bold">APPROVED</span> (State valid, Cooldown expired, No dispute logged, Attempts 1/3)
              </p>
            </div>

            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-blue-500 absolute -left-[21px] top-1" />
              <div className="text-slate-400 text-[10px]">20:14:07 UTC</div>
              <div className="font-bold text-blue-400">ACT: dispatch_payment_link</div>
              <p className="text-slate-300 font-sans text-xs mt-0.5">
                Created Razorpay Payment Link reference `prysm_{c.id}_1`.
              </p>
            </div>
          </div>
        </div>

        {/* Right: Financial Reconciliation & Order Line Items */}
        <div className="col-span-5 space-y-6">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
              <DollarSign className="w-4 h-4 text-emerald-400" />
              <span>Financial Reconciliation Model</span>
            </h3>

            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 font-mono text-xs space-y-1.5 text-slate-300">
              <div className="flex justify-between">
                <span>Subtotal ({c.items?.length || 1} items):</span>
                <span>₹{(reconciliation.subtotal_paise / 100).toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-slate-500">
                <span>- Claimed Discount:</span>
                <span>₹{(reconciliation.claimed_discount_paise / 100).toFixed(2)}</span>
              </div>
              <div className="border-t border-slate-800 pt-1.5 flex justify-between font-bold text-slate-100">
                <span>= Expected Total:</span>
                <span>₹{(reconciliation.expected_amount_paise / 100).toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-emerald-400">
                <span>- Verified Paid:</span>
                <span>₹{(reconciliation.verified_paid_paise / 100).toFixed(2)}</span>
              </div>
              <div className="border-t border-slate-800 pt-1.5 flex justify-between font-bold text-amber-400 text-sm">
                <span>= OUTSTANDING BALANCE:</span>
                <span>₹{(reconciliation.outstanding_balance_paise / 100).toFixed(2)}</span>
              </div>
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <h3 className="text-sm font-bold text-slate-200 mb-3">Order Line Items</h3>
            <div className="space-y-2">
              {c.items?.map((it: any, i: number) => (
                <div key={i} className="flex items-center justify-between text-xs bg-slate-950 p-2.5 rounded border border-slate-800">
                  <div>
                    <span className="font-semibold text-slate-200 block">{it.name}</span>
                    <span className="text-[10px] text-slate-500 font-mono">Qty: {it.quantity} × ₹{(it.unit_price_paise/100).toFixed(2)}</span>
                  </div>
                  <span className="font-mono font-bold text-slate-200">₹{(it.total_item_paise/100).toFixed(2)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
