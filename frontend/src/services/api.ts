import type {
  AuthResponse,
  ChatResponse,
  DashboardStats,
  EvaluationRun,
  KnowledgeDocument,
  Ticket,
  User,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE || "";

function authHeaders(token?: string | null): HeadersInit {
  const headers: HeadersInit = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null,
): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...authHeaders(token),
      ...(options.headers || {}),
    },
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({ detail: response.statusText }));
    const message = detail.detail;
    if (typeof message === "string") throw new Error(message);
    if (Array.isArray(message)) {
      throw new Error(message.map((item) => item.msg || JSON.stringify(item)).join("; "));
    }
    throw new Error("Request failed");
  }
  if (response.status === 204) return undefined as T;
  return response.json();
}

export const api = {
  login(email: string, password: string) {
    return request<AuthResponse>("/api/auth/login/json", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },
  me(token: string) {
    return request<User>("/api/auth/me", {}, token);
  },
  chat(
    token: string,
    payload: {
      message: string;
      session_id?: string;
      confirm_action?: boolean;
      pending_tool?: Record<string, unknown> | null;
    },
  ) {
    return request<ChatResponse>("/api/chat", { method: "POST", body: JSON.stringify(payload) }, token);
  },
  tickets(token: string, params: Record<string, string> = {}) {
    const qs = new URLSearchParams(params).toString();
    return request<Ticket[]>(`/api/tickets${qs ? `?${qs}` : ""}`, {}, token);
  },
  updateTicket(token: string, id: number, body: Record<string, string>) {
    return request<Ticket>(`/api/tickets/${id}`, { method: "PATCH", body: JSON.stringify(body) }, token);
  },
  escalateTicket(token: string, id: number, body: Record<string, string>) {
    return request(`/api/tickets/${id}/escalate`, { method: "POST", body: JSON.stringify(body) }, token);
  },
  dashboardStats(token: string) {
    return request<DashboardStats>("/api/dashboard/stats", {}, token);
  },
  dashboardActivity(token: string) {
    return request<Array<{ id: string; type: string; description: string; timestamp: string }>>(
      "/api/dashboard/activity",
      {},
      token,
    );
  },
  knowledge(token: string) {
    return request<KnowledgeDocument[]>("/api/knowledge", {}, token);
  },
  async uploadKnowledge(token: string, file: File) {
    const form = new FormData();
    form.append("file", file);
    const response = await fetch(`${API_BASE}/api/knowledge/upload`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: form,
    });
    if (!response.ok) {
      const detail = await response.json().catch(() => ({ detail: response.statusText }));
      const message = detail.detail;
      if (typeof message === "string") throw new Error(message);
      if (Array.isArray(message)) {
        throw new Error(message.map((item: { msg?: string }) => item.msg || JSON.stringify(item)).join("; "));
      }
      throw new Error("Upload failed");
    }
    return response.json() as Promise<KnowledgeDocument>;
  },
  deleteKnowledge(token: string, id: number) {
    return request<void>(`/api/knowledge/${id}`, { method: "DELETE" }, token);
  },
  reindexKnowledge(token: string) {
    return request<{ indexed_count: number }>("/api/knowledge/reindex", { method: "POST" }, token);
  },
  evaluationResults(token: string) {
    return request<EvaluationRun[]>("/api/evaluation/results", {}, token);
  },
  runEvaluation(token: string, body: Record<string, unknown>) {
    return request<EvaluationRun>("/api/evaluation/run", { method: "POST", body: JSON.stringify(body) }, token);
  },
};
