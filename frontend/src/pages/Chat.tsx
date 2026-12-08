import { FormEvent, useState } from "react";
import { AlertTriangle, Loader2, Send, Sparkles } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { ChatMessage, Citation } from "../types";

function CitationCard({ citation }: { citation: Citation }) {
  return (
    <div className="rounded-lg border border-brand-100 bg-brand-50 p-3 text-xs text-slate-700">
      <p className="font-semibold text-brand-700">
        {citation.document_name}
        {citation.page_number ? ` · p.${citation.page_number}` : ""}
      </p>
      <p className="mt-1 line-clamp-3">{citation.excerpt}</p>
      <p className="mt-1 text-slate-500">Score {citation.score.toFixed(2)}</p>
    </div>
  );
}

export default function Chat() {
  const { token } = useAuth();
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "Hello! I can answer questions from the synthetic knowledge base, look up tickets, create tickets, and escalate to a human agent.",
    },
  ]);
  const [pendingTool, setPendingTool] = useState<Record<string, unknown> | null>(null);

  async function send(message: string, confirm = false) {
    if (!token || !message.trim()) return;
    setLoading(true);
    setError("");
    if (!confirm) {
      setMessages((prev) => [
        ...prev,
        { id: crypto.randomUUID(), role: "user", content: message },
      ]);
    }
    try {
      const response = await api.chat(token, {
        message,
        session_id: sessionId,
        confirm_action: confirm,
        pending_tool: confirm ? pendingTool : null,
      });
      setSessionId(response.session_id);
      setPendingTool(response.requires_confirmation ? response.pending_tool || null : null);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          citations: response.citations,
          confidence: response.confidence,
          needs_escalation: response.needs_escalation,
          requires_confirmation: response.requires_confirmation,
          pending_tool: response.pending_tool,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat failed");
    } finally {
      setLoading(false);
      setInput("");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void send(input);
  }

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col md:h-full">
      <header className="border-b border-slate-200 px-6 py-4">
        <h2 className="text-lg font-semibold text-slate-900">Customer Support Chat</h2>
        <p className="text-sm text-slate-500">RAG answers with citations, tickets, and escalation</p>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-2xl rounded-2xl px-4 py-3 text-sm ${
                message.role === "user"
                  ? "bg-brand-600 text-white"
                  : "border border-slate-200 bg-slate-50 text-slate-800"
              }`}
            >
              <p className="whitespace-pre-wrap">{message.content}</p>
              {typeof message.confidence === "number" && message.role === "assistant" && (
                <p className="mt-2 text-xs text-slate-500">
                  Confidence {message.confidence.toFixed(2)}
                  {message.needs_escalation ? " · Escalation suggested" : ""}
                </p>
              )}
              {message.needs_escalation && (
                <div className="mt-2 flex items-center gap-2 rounded-md bg-amber-50 px-2 py-1 text-xs text-amber-700">
                  <AlertTriangle size={14} /> Human escalation may be needed
                </div>
              )}
              {message.citations && message.citations.length > 0 && (
                <div className="mt-3 grid gap-2">
                  {message.citations.map((citation, idx) => (
                    <CitationCard key={`${citation.document_name}-${idx}`} citation={citation} />
                  ))}
                </div>
              )}
              {message.requires_confirmation && (
                <button
                  className="mt-3 rounded-md bg-brand-600 px-3 py-1.5 text-xs font-medium text-white"
                  onClick={() => void send("Confirmed", true)}
                >
                  Confirm action
                </button>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <Loader2 className="animate-spin" size={16} /> Thinking...
          </div>
        )}
      </div>

      <form onSubmit={onSubmit} className="border-t border-slate-200 p-4">
        {error && <p className="mb-2 text-sm text-red-600">{error}</p>}
        <div className="flex gap-2">
          <input
            className="flex-1 rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-brand-500"
            placeholder="Ask about passwords, billing, tickets..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="inline-flex items-center gap-2 rounded-xl bg-brand-600 px-4 py-3 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            <Send size={16} /> Send
          </button>
        </div>
        <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-500">
          <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-1">
            <Sparkles size={12} /> Try: How do I reset my password?
          </span>
          <span className="rounded-full bg-slate-100 px-2 py-1">Try: Status of ticket TKT-100001</span>
        </div>
      </form>
    </div>
  );
}
