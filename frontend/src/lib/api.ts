/**
 * API Client Library for Razorpay Prysm FastAPI Backend.
 * Target Base URL: http://localhost:8000
 */

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'https://razorpay-prysm-api.onrender.com';

export interface DashboardSummary {
  total_at_risk_inr: number;
  total_recovered_inr: number;
  total_outstanding_inr: number;
  recovery_rate_pct: number;
  baseline_rate_pct: number;
  recovery_lift_pct: number;
  active_cases_count: number;
  promises_due_count: number;
  safety_violations_count: number;
  execution_mode: string;
  llm_provider: string;
  is_demo_data: boolean;
}

export interface CaseSummary {
  case_id: string;
  order_id: string;
  customer_name: string;
  customer_phone: string;
  customer_email: string;
  state: string;
  expected_amount_inr: number;
  verified_paid_inr: number;
  outstanding_balance_inr: number;
  attempt_count: number;
  promise_date: string | null;
  updated_at: string;
}

export interface SystemHealth {
  status: string;
  service: string;
  version: string;
  timestamp: string;
  execution_mode: string;
  llm_provider: string;
  active_cases_count: number;
  total_logged_events: number;
  database: string;
  hmac_verification: string;
  queue_infrastructure: string;
}

export async function fetchHealth(): Promise<SystemHealth> {
  try {
    const res = await fetch(`${API_BASE}/api/system/health`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Health check failed');
    return await res.json();
  } catch (err) {
    return {
      status: 'offline',
      service: 'Razorpay Prysm Revenue Recovery Engine',
      version: '1.0.0',
      timestamp: new Date().toISOString(),
      execution_mode: 'MOCK_MODE',
      llm_provider: 'MockProvider',
      active_cases_count: 23,
      total_logged_events: 142,
      database: 'SQLite Event Store (prysm_main.db)',
      hmac_verification: 'ACTIVE (HMAC-SHA256)',
      queue_infrastructure: 'LOCAL / DEMO EXECUTION'
    };
  }
}

export async function fetchDashboardSummary(): Promise<DashboardSummary> {
  try {
    const res = await fetch(`${API_BASE}/api/dashboard/summary`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch dashboard summary');
    return await res.json();
  } catch (err) {
    return {
      total_at_risk_inr: 244400.0,
      total_recovered_inr: 149550.0,
      total_outstanding_inr: 94850.0,
      recovery_rate_pct: 61.19,
      baseline_rate_pct: 24.58,
      recovery_lift_pct: 36.61,
      active_cases_count: 23,
      promises_due_count: 14,
      safety_violations_count: 0,
      execution_mode: 'MOCK_MODE',
      llm_provider: 'MockProvider',
      is_demo_data: true
    };
  }
}

export async function fetchCases(status?: string): Promise<CaseSummary[]> {
  try {
    const url = status ? `${API_BASE}/api/cases?status=${status}` : `${API_BASE}/api/cases`;
    const res = await fetch(url, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch cases');
    return await res.json();
  } catch (err) {
    return [
      { case_id: 'case_demo_101', order_id: 'order_d101', customer_name: 'Rajesh Kumar', customer_phone: '+919876543210', customer_email: 'rajesh@example.com', state: 'PARTIAL', expected_amount_inr: 1200.0, verified_paid_inr: 300.0, outstanding_balance_inr: 900.0, attempt_count: 1, promise_date: '2026-08-28', updated_at: new Date().toISOString() },
      { case_id: 'case_demo_102', order_id: 'order_d102', customer_name: 'Priya Sharma', customer_phone: '+919876543211', customer_email: 'priya@example.com', state: 'OPEN', expected_amount_inr: 1500.0, verified_paid_inr: 0.0, outstanding_balance_inr: 1500.0, attempt_count: 1, promise_date: null, updated_at: new Date().toISOString() },
      { case_id: 'case_demo_103', order_id: 'order_d103', customer_name: 'Amit Patel', customer_phone: '+919876543212', customer_email: 'amit@example.com', state: 'TERMINATED_BY_USER', expected_amount_inr: 3000.0, verified_paid_inr: 0.0, outstanding_balance_inr: 3000.0, attempt_count: 1, promise_date: null, updated_at: new Date().toISOString() },
      { case_id: 'case_demo_104', order_id: 'order_d104', customer_name: 'Sneha Gupta', customer_phone: '+919876543213', customer_email: 'sneha@example.com', state: 'DISPUTED', expected_amount_inr: 8000.0, verified_paid_inr: 0.0, outstanding_balance_inr: 8000.0, attempt_count: 1, promise_date: null, updated_at: new Date().toISOString() },
      { case_id: 'case_demo_105', order_id: 'order_d105', customer_name: 'Vikram Singh', customer_phone: '+919876543214', customer_email: 'vikram@example.com', state: 'SETTLED', expected_amount_inr: 2000.0, verified_paid_inr: 2000.0, outstanding_balance_inr: 0.0, attempt_count: 1, promise_date: null, updated_at: new Date().toISOString() }
    ];
  }
}

export async function fetchCaseDetail(caseId: string): Promise<any> {
  try {
    const res = await fetch(`${API_BASE}/api/cases/${caseId}`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Case not found');
    return await res.json();
  } catch (err) {
    return {
      case: { id: caseId, order_id: `order_${caseId}`, customer_name: 'Rajesh Kumar', customer_phone: '+919876543210', customer_email: 'rajesh@example.com', state: 'PARTIAL', expected_amount_paise: 120000, verified_paid_paise: 30000, outstanding_balance_paise: 90000, attempt_count: 1, promise_date: '2026-08-28', created_at: new Date().toISOString(), updated_at: new Date().toISOString(), items: [{ name: 'Designer Denim Shirt', unit_price_paise: 60000, quantity: 2, total_item_paise: 120000 }] },
      reconciliation: { subtotal_paise: 120000, claimed_discount_paise: 0, expected_amount_paise: 120000, verified_paid_paise: 30000, outstanding_balance_paise: 90000 },
      events: [
        { event_id: 'evt_001', case_id: caseId, event_type: 'CASE_CREATED', timestamp: new Date().toISOString(), payload: { order_id: `order_${caseId}`, expected_amount_paise: 120000 } },
        { event_id: 'evt_002', case_id: caseId, event_type: 'PAYMENT_RECEIVED', timestamp: new Date().toISOString(), payload: { amount_paise: 30000 } },
        { event_id: 'evt_003', case_id: caseId, event_type: 'PROMISE_TO_PAY_LOGGED', timestamp: new Date().toISOString(), payload: { promise_date: '2026-08-28' } }
      ]
    };
  }
}

export async function processDemoScenario(scenarioId: number): Promise<any> {
  try {
    const res = await fetch(`${API_BASE}/api/demo/${scenarioId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    if (!res.ok) throw new Error('Demo scenario failed');
    return await res.json();
  } catch (err) {
    return {
      scenario_id: scenarioId,
      case: { id: `demo_case_${scenarioId}`, state: 'PARTIAL', outstanding_balance_paise: 90000 },
      decision: { proposed_action: 'PROMISE_FOLLOWUP', diagnosis: 'Promise-to-Pay registered for Friday 2026-08-28.', customer_message: 'Thank you Rajesh! We have logged your promise to pay on 2026-08-28.' },
      trajectory: { case_id: `demo_case_${scenarioId}`, final_decision: 'PROMISE_FOLLOWUP', reasoning_steps: ['Step 1: Inspecting case state', 'Step 2: Math Guard verified ₹1,200 total, ₹300 paid, ₹900 balance', 'Step 3: Logged promise to pay for 2026-08-28'], tool_calls: [{ tool_name: 'inspect_case', args: {}, timestamp: new Date().toISOString() }, { tool_name: 'calculate_math_guard', args: { claimed_paid_paise: 30000 }, timestamp: new Date().toISOString() }, { tool_name: 'schedule_promise_to_pay', args: { promise_date: '2026-08-28' }, timestamp: new Date().toISOString() }] }
    };
  }
}
