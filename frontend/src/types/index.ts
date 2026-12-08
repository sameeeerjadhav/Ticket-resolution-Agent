export type UserRole = "customer" | "support_agent" | "admin";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Citation {
  document_id?: string | null;
  document_name: string;
  chunk_id?: string | null;
  page_number?: number | null;
  excerpt: string;
  score: number;
}

export interface ChatResponse {
  session_id: string;
  answer: string;
  citations: Citation[];
  confidence: number;
  needs_escalation: boolean;
  retrieved_documents: Citation[];
  tool_used?: string | null;
  tool_result?: Record<string, unknown> | null;
  requires_confirmation: boolean;
  pending_tool?: Record<string, unknown> | null;
  latency_ms: number;
}

export interface Ticket {
  id: number;
  ticket_number: string;
  customer_id: number;
  subject: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  assigned_agent?: string | null;
  created_at: string;
  updated_at: string;
  customer_email?: string | null;
  customer_name?: string | null;
}

export interface KnowledgeDocument {
  id: number;
  filename: string;
  file_type: string;
  uploaded_at: string;
  chunk_count: number;
  status: string;
}

export interface DashboardStats {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  escalated_tickets: number;
  resolution_rate: number;
  ai_resolution_rate: number;
  average_response_time_ms: number;
  total_conversations: number;
  pending_escalations: number;
}

export interface EvaluationRun {
  id: number;
  run_name: string;
  config_json: string;
  total_questions: number;
  correct_answers: number;
  failed_answers: number;
  retrieval_hit_rate: number;
  faithfulness_score: number;
  avg_latency_ms: number;
  tool_success_rate: number;
  escalation_accuracy: number;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  confidence?: number;
  needs_escalation?: boolean;
  requires_confirmation?: boolean;
  pending_tool?: Record<string, unknown> | null;
}
