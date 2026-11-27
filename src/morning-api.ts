/** Shared API client for the team contract. Paths are proxied by Vite in development. */
export type Step = "ask_breakfast" | "ask_followup" | "need_confirm" | "ordered" | "replanned" | "skipped" | "error";
export type OrderPlan = {
  order_id: string | null;
  menu_id: string;
  menu_name: string;
  store_id: string;
  store_name: string;
  price_krw: number;
  arrival_at: string;
  prep_start_at: string;
  ready_at: string;
  pickup_at: string;
  wait_min: number;
  safety_margin_min: number;
  status: string;
};
export type AgentReply = {
  thread_id: string;
  step: Step;
  message: string;
  options: string[];
  order: OrderPlan | null;
  reason: string | null;
};
const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : `서버 오류 (${response.status})`);
  return payload as T;
}
export const morningAPI = {
  start: (user_id: string, date: string, woke_at: string) => api<AgentReply>("/morning/start", {
    method: "POST", body: JSON.stringify({ user_id, date, woke_at }),
  }),
  resume: (thread_id: string, answer: string, free_text?: string) => api<AgentReply>("/morning/resume", {
    method: "POST", body: JSON.stringify({ thread_id, answer, free_text }),
  }),
  getOrder: (order_id: string) => api<OrderPlan>(`/orders/${encodeURIComponent(order_id)}`),
  delay: (order_id: string, notice_text: string) => api<AgentReply>("/demo/delay", {
    method: "POST", body: JSON.stringify({ order_id, notice_text }),
  }),
};
