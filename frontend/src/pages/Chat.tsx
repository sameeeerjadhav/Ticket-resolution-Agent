import { FormEvent, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import {
  AlertTriangle,
  BookOpen,
  Bot,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Loader2,
  Send,
  Sparkles,
  UserRound,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { ChatMessage, Citation } from "../types";
import { Badge } from "../components/ui";

const suggestions = [
  "How do I reset my Sanjivani SSO password?",
  "SU-Student Wi-Fi keeps disconnecting in hostel",
  "What is the status of ticket TKT-100001?",
  "My LMS courses are missing after registration",
];

function CitationSources({ citations }: { citations: Citation[] }) {
  const [open, setOpen] = useState(false);
  const shown = citations.slice(0, 3);

  return (
    <div className="mt-3">
      <button
        type="button"
        className="inline-flex items-center gap-1.5 rounded-lg border border-ink-100 bg-ink-50 px-2.5 py-1.5 text-xs font-semibold text-ink-700 transition hover:border-brand-200 hover:bg-brand-50 hover:text-brand-700"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
      >
        {open ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
        <BookOpen size={13} />
        {open ? "Hide sources" : `View sources (${shown.length})`}
      </button>

      {open && (
        <div className="mt-2 grid gap-2 animate-fade-up">
          {shown.map((citation, idx) => (
            <div
              key={`${citation.document_name}-${idx}`}
              className="rounded-xl border border-brand-100 bg-brand-50/80 p-3"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-2 text-brand-700">
                  <BookOpen size={14} />
                  <p className="text-xs font-semibold">
                    {citation.document_name}
                    {citation.page_number ? ` · p.${citation.page_number}` : ""}
                  </p>
                </div>
                <span className="text-[11px] font-medium text-ink-500">
                  {(citation.score * 100).toFixed(0)}% match
                </span>
              </div>
              <p className="mt-2 line-clamp-3 text-xs leading-relaxed text-ink-700">
                {citation.excerpt}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function Chat() {
  const { token, user } = useAuth();
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "Hi — I’m Resolva, the Sanjivani University campus IT helpdesk assistant. Ask about SSO, Wi-Fi, LMS, fees, exams, library access, or lab software. I can also look up tickets and escalate to a human agent.",
    },
  ]);
  const [pendingTool, setPendingTool] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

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
    <div className="flex h-full min-h-[70vh] flex-col">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-ink-100 px-6 py-5">
        <div>
          <h1 className="page-title">Sanjivani Helpdesk Chat</h1>
          <p className="page-subtitle">SSO, Wi-Fi, LMS, fees, exams — clear answers with optional sources</p>
        </div>
        <div className="flex items-center gap-2">
          <Badge tone="blue">Session live</Badge>
          <Badge tone="neutral">{user?.name}</Badge>
        </div>
      </header>

      <div className="chat-scroll flex-1 space-y-5 overflow-y-auto px-4 py-5 md:px-6">
        {messages.map((message) => {
          const isUser = message.role === "user";
          return (
            <div
              key={message.id}
              className={`msg-enter flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}
            >
              {!isUser && (
                <div className="mt-1 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-brand-600 text-white shadow-lift">
                  <Bot size={16} />
                </div>
              )}
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  isUser
                    ? "rounded-br-md bg-brand-600 text-white shadow-lift"
                    : "rounded-bl-md border border-ink-100 bg-white text-ink-900"
                }`}
              >
                {isUser ? (
                  <p className="whitespace-pre-wrap">{message.content}</p>
                ) : (
                  <div className="chat-md">
                    <ReactMarkdown>{message.content}</ReactMarkdown>
                  </div>
                )}

                {typeof message.confidence === "number" && !isUser && (
                  <div className="mt-3 flex flex-wrap items-center gap-2">
                    <Badge tone="blue">Confidence {(message.confidence * 100).toFixed(0)}%</Badge>
                    {message.needs_escalation ? (
                      <Badge tone="amber">Escalation suggested</Badge>
                    ) : (
                      <Badge tone="mint">
                        <CheckCircle2 size={12} /> Grounded
                      </Badge>
                    )}
                  </div>
                )}

                {message.needs_escalation && !isUser && (
                  <div className="mt-3 flex items-start gap-2 rounded-xl border border-amber-100 bg-soft-amber px-3 py-2 text-xs text-amber-800">
                    <AlertTriangle size={14} className="mt-0.5 shrink-0" />
                    A human agent may be needed if this doesn’t fully resolve the issue.
                  </div>
                )}

                {message.citations && message.citations.length > 0 && !isUser && (
                  <CitationSources citations={message.citations} />
                )}

                {message.requires_confirmation && (
                  <button
                    className="btn-primary mt-3"
                    onClick={() => void send("Confirmed", true)}
                  >
                    Confirm action
                  </button>
                )}
              </div>
              {isUser && (
                <div className="mt-1 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-ink-100 text-ink-700">
                  <UserRound size={16} />
                </div>
              )}
            </div>
          );
        })}

        {loading && (
          <div className="flex items-center gap-3 text-sm text-ink-500">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-50 text-brand-600">
              <Loader2 className="animate-spin" size={16} />
            </div>
            <span className="animate-soft-pulse">Resolva is thinking…</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="border-t border-ink-100 bg-gradient-to-t from-white to-white/80 px-4 py-4 md:px-6">
        {error && (
          <p className="mb-3 rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
            {error}
          </p>
        )}

        <div className="mb-3 flex flex-wrap gap-2">
          {suggestions.map((item) => (
            <button
              key={item}
              type="button"
              className="chip transition hover:border-brand-200 hover:bg-brand-50 hover:text-brand-700"
              onClick={() => void send(item)}
              disabled={loading}
            >
              <Sparkles size={12} />
              {item}
            </button>
          ))}
        </div>

        <form onSubmit={onSubmit} className="flex items-stretch gap-2">
          <div className="min-w-0 flex-1">
            <textarea
              className="field min-h-[52px] resize-none"
              rows={2}
              placeholder="Ask about Sanjivani SSO, Wi-Fi, LMS, fees, exams, or ticket status…"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  void send(input);
                }
              }}
            />
          </div>
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="btn-primary self-stretch px-5"
          >
            <Send size={16} />
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
