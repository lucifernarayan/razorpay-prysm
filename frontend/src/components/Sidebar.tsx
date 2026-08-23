"use client";

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { 
  LayoutDashboard, 
  FolderKanban, 
  Bot, 
  Handshake, 
  BarChart3, 
  Zap, 
  FileText, 
  Activity, 
  ShieldCheck,
  ChevronRight
} from 'lucide-react';

export default function Sidebar() {
  const pathname = usePathname();

  const navItems = [
    { label: 'Overview', path: '/', icon: LayoutDashboard },
    { label: 'Recovery Cases', path: '/cases', icon: FolderKanban },
    { label: 'Agent Console', path: '/console', icon: Bot },
    { label: 'Promise-to-Pay', path: '/promises', icon: Handshake },
    { label: 'Revenue Analytics', path: '/analytics', icon: BarChart3 },
    { label: 'Benchmark Lab', path: '/benchmark', icon: Zap },
    { label: 'Audit Trail', path: '/audit', icon: FileText },
    { label: 'System Health', path: '/health', icon: Activity },
    { label: 'Why Prysm?', path: '/why-prysm', icon: ShieldCheck },
  ];

  return (
    <aside className="w-64 bg-[#0F172A] border-r border-slate-800 flex flex-col h-screen sticky top-0 select-none">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800 flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-blue-600 flex items-center justify-center font-bold text-white text-sm shadow-lg shadow-blue-500/20">
              ⚡
            </div>
            <span className="font-bold text-lg tracking-tight text-slate-100">PRYSM</span>
          </div>
          <p className="text-[11px] text-slate-400 mt-1 font-medium tracking-wide uppercase">Revenue Recovery</p>
        </div>
        <span className="text-[10px] bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2 py-0.5 rounded font-mono">v1.0</span>
      </div>

      {/* Navigation Menu */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <p className="px-3 text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-2">Control Plane</p>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.path || (item.path !== '/' && pathname.startsWith(item.path));
          return (
            <Link
              key={item.path}
              href={item.path}
              className={`flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-medium transition-all ${
                isActive
                  ? 'bg-blue-600/15 text-blue-400 border border-blue-500/20 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Icon className={`w-4 h-4 ${isActive ? 'text-blue-400' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </div>
              {isActive && <ChevronRight className="w-3.5 h-3.5 text-blue-400" />}
            </Link>
          );
        })}
      </nav>

      {/* Environment Footer */}
      <div className="p-4 border-t border-slate-800 bg-[#0B1120] space-y-2">
        <div className="flex items-center justify-between text-[11px]">
          <span className="text-slate-400">Environment</span>
          <span className="flex items-center gap-1.5 text-blue-400 font-mono font-medium">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse" />
            TEST MODE
          </span>
        </div>
        <div className="flex items-center justify-between text-[11px]">
          <span className="text-slate-400">Agent LLM</span>
          <span className="text-slate-300 font-mono font-medium">Groq / GPT-20B</span>
        </div>
        <div className="flex items-center justify-between text-[11px]">
          <span className="text-slate-400">Sub-Ledger</span>
          <span className="text-emerald-400 font-mono font-medium">SQLite Events</span>
        </div>
      </div>
    </aside>
  );
}
