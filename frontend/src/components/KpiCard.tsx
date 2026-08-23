import { TrendingUp, TrendingDown } from 'lucide-react';

interface KpiCardProps {
  title: string;
  value: string;
  subtext?: string;
  delta?: string;
  isPositive?: boolean;
  highlight?: boolean;
}

export default function KpiCard({ title, value, subtext, delta, isPositive = true, highlight = false }: KpiCardProps) {
  return (
    <div className={`p-4 rounded-xl border transition-all ${
      highlight 
        ? 'bg-gradient-to-br from-blue-950/40 to-slate-900 border-blue-500/30 shadow-lg shadow-blue-950/20' 
        : 'bg-[#0F172A] border-slate-800 hover:border-slate-700'
    }`}>
      <p className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">{title}</p>
      <div className="flex items-baseline justify-between mt-2">
        <h3 className="text-2xl font-bold text-slate-100 tracking-tight">{value}</h3>
        {delta && (
          <span className={`inline-flex items-center text-xs font-semibold px-2 py-0.5 rounded-full ${
            isPositive 
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' 
              : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
          }`}>
            {isPositive ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
            {delta}
          </span>
        )}
      </div>
      {subtext && <p className="text-xs text-slate-500 mt-1.5 font-normal">{subtext}</p>}
    </div>
  );
}
