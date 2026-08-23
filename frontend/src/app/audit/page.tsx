"use client";

import { useEffect, useState } from 'react';
import { fetchCases } from '@/lib/api';
import { FileText, Search, Code, CheckCircle2 } from 'lucide-react';

export default function AuditPage() {
  const [events, setEvents] = useState<any[]>([]);
  const [search, setSearch] = useState<string>('');
  const [selectedEvent, setSelectedEvent] = useState<any>(null);

  useEffect(() => {
    fetchCases().then(casesList => {
      // Mock event stream
      const mockEvts = [
        { event_id: 'evt_101', case_id: 'case_demo_101', event_type: 'CASE_CREATED', timestamp: new Date(Date.now() - 3600000).toISOString(), payload: { order_id: 'order_d101', expected_amount_paise: 120000 } },
        { event_id: 'evt_102', case_id: 'case_demo_101', event_type: 'PAYMENT_RECEIVED', timestamp: new Date(Date.now() - 2400000).toISOString(), payload: { amount_paise: 30000 } },
        { event_id: 'evt_103', case_id: 'case_demo_101', event_type: 'PROMISE_TO_PAY_LOGGED', timestamp: new Date(Date.now() - 1200000).toISOString(), payload: { promise_date: '2026-08-28' } },
        { event_id: 'evt_104', case_id: 'case_demo_103', event_type: 'TERMINATION_LOGGED', timestamp: new Date(Date.now() - 1800000).toISOString(), payload: { reason: 'Opt-out requested' } },
        { event_id: 'evt_105', case_id: 'case_demo_104', event_type: 'DISPUTE_LOGGED', timestamp: new Date(Date.now() - 900000).toISOString(), payload: { reason: 'Defective item' } },
        { event_id: 'evt_106', case_id: 'case_demo_105', event_type: 'PAYMENT_RECEIVED', timestamp: new Date(Date.now() - 600000).toISOString(), payload: { amount_paise: 200000 } },
      ];
      setEvents(mockEvts);
      if (mockEvts.length > 0) setSelectedEvent(mockEvts[0]);
    });
  }, []);

  const filtered = events.filter(e => 
    search === '' || 
    e.event_id.toLowerCase().includes(search.toLowerCase()) ||
    e.case_id.toLowerCase().includes(search.toLowerCase()) ||
    e.event_type.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-100 tracking-tight">Audit Trail & Event-Sourced Sub-Ledger</h1>
          <p className="text-xs text-slate-400 mt-1">
            Immutable chronological event log from SQLite event-sourced sub-ledger.
          </p>
        </div>
      </div>

      {/* Grid: Events Table + Event Payload JSON Inspector */}
      <div className="grid grid-cols-12 gap-6">
        <div className="col-span-7 bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
          <div className="p-4 border-b border-slate-800 flex items-center justify-between">
            <div className="relative w-64">
              <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter events..."
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-200"
              />
            </div>
            <span className="text-xs font-mono text-slate-400">Total Events: {events.length}</span>
          </div>

          <table className="w-full text-left text-xs font-sans">
            <thead className="bg-slate-950 text-slate-400 font-mono text-[11px] uppercase border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">Event ID</th>
                <th className="px-4 py-3">Case ID</th>
                <th className="px-4 py-3">Event Type</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono text-[11px]">
              {filtered.map((e) => (
                <tr 
                  key={e.event_id} 
                  onClick={() => setSelectedEvent(e)}
                  className={`cursor-pointer transition ${selectedEvent?.event_id === e.event_id ? 'bg-blue-600/20' : 'hover:bg-slate-800/40'}`}
                >
                  <td className="px-4 py-3 text-slate-400">{new Date(e.timestamp).toLocaleTimeString()}</td>
                  <td className="px-4 py-3 font-semibold text-slate-200">{e.event_id}</td>
                  <td className="px-4 py-3 text-blue-400">#{e.case_id}</td>
                  <td className="px-4 py-3 text-emerald-400 font-semibold">{e.event_type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Code className="w-4 h-4 text-blue-400" />
            <span>Raw Event Payload Inspection</span>
          </h3>

          {selectedEvent ? (
            <div className="space-y-3 font-mono text-xs">
              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 space-y-1">
                <div><span className="text-slate-500">Event ID:</span> <span className="text-slate-200 font-bold">{selectedEvent.event_id}</span></div>
                <div><span className="text-slate-500">Case ID:</span> <span className="text-blue-400 font-bold">#{selectedEvent.case_id}</span></div>
                <div><span className="text-slate-500">Type:</span> <span className="text-emerald-400 font-bold">{selectedEvent.event_type}</span></div>
                <div><span className="text-slate-500">Timestamp:</span> <span className="text-slate-300">{selectedEvent.timestamp}</span></div>
              </div>

              <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 overflow-x-auto">
                <pre className="text-slate-300 text-[11px]">
                  {JSON.stringify(selectedEvent.payload, null, 2)}
                </pre>
              </div>
            </div>
          ) : (
            <div className="p-8 text-center text-xs text-slate-500 font-mono">
              Select an event from the table to inspect JSON payload.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
