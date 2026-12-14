import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { Ticket } from "../types";
import { Badge, EmptyState, PageHeader } from "../components/ui";

const priorityTone: Record<string, "neutral" | "blue" | "amber" | "rose"> = {
  Low: "neutral",
  Medium: "blue",
  High: "amber",
  Critical: "rose",
};

const statusTone: Record<string, "neutral" | "blue" | "mint" | "amber" | "rose"> = {
  Open: "blue",
  "In Progress": "amber",
  Resolved: "mint",
  Escalated: "rose",
  Closed: "neutral",
};

export default function Tickets() {
  const { token, user } = useAuth();
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [selected, setSelected] = useState<Ticket | null>(null);
  const [error, setError] = useState("");

  async function load() {
    if (!token) return;
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (status) params.status = status;
    try {
      const rows = await api.tickets(token, params);
      setTickets(rows);
      if (!selected && rows[0]) setSelected(rows[0]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load tickets");
    }
  }

  useEffect(() => {
    void load();
  }, [token]);

  async function updateStatus(ticket: Ticket, next: string) {
    if (!token) return;
    const updated = await api.updateTicket(token, ticket.id, { status: next });
    setTickets((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    setSelected(updated);
  }

  return (
    <div className="flex h-full flex-col">
      <PageHeader
        title="Ticket Management"
        subtitle="Search, filter, and update support tickets"
        actions={<Badge tone="blue">{tickets.length} shown</Badge>}
      />

      <div className="space-y-4 p-6">
        <div className="flex flex-wrap gap-2">
          <div className="relative min-w-[240px] flex-1">
            <Search size={16} className="pointer-events-none absolute left-3 top-3 text-ink-500" />
            <input
              className="field pl-9"
              placeholder="Search subject or ticket #"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select className="field w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            {["Open", "In Progress", "Resolved", "Escalated", "Closed"].map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <button onClick={() => void load()} className="btn-primary">
            Apply filters
          </button>
        </div>

        {error && (
          <p className="rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
            {error}
          </p>
        )}

        <div className="grid gap-4 lg:grid-cols-[1.15fr_0.85fr]">
          <div className="overflow-hidden rounded-2xl border border-ink-100 bg-white">
            <table className="min-w-full text-left text-sm">
              <thead className="bg-ink-50 text-ink-500">
                <tr>
                  <th className="px-4 py-3 font-semibold">Ticket</th>
                  <th className="px-4 py-3 font-semibold">Subject</th>
                  <th className="px-4 py-3 font-semibold">Priority</th>
                  <th className="px-4 py-3 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {tickets.map((ticket) => (
                  <tr
                    key={ticket.id}
                    className={`cursor-pointer border-t border-ink-100 transition hover:bg-brand-50/60 ${
                      selected?.id === ticket.id ? "bg-brand-50" : ""
                    }`}
                    onClick={() => setSelected(ticket)}
                  >
                    <td className="px-4 py-3 font-semibold text-ink-900">{ticket.ticket_number}</td>
                    <td className="px-4 py-3 text-ink-700">{ticket.subject}</td>
                    <td className="px-4 py-3">
                      <Badge tone={priorityTone[ticket.priority] || "neutral"}>{ticket.priority}</Badge>
                    </td>
                    <td className="px-4 py-3">
                      <Badge tone={statusTone[ticket.status] || "neutral"}>{ticket.status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {tickets.length === 0 && (
              <div className="p-4">
                <EmptyState title="No tickets found" body="Try adjusting your search or filters." />
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-ink-100 bg-white p-5">
            {selected ? (
              <div className="space-y-4 animate-fade-up">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="font-display text-lg font-semibold text-ink-900">
                    {selected.ticket_number}
                  </h3>
                  <Badge tone={statusTone[selected.status] || "neutral"}>{selected.status}</Badge>
                  <Badge tone={priorityTone[selected.priority] || "neutral"}>
                    {selected.priority}
                  </Badge>
                </div>
                <div>
                  <p className="text-base font-semibold text-ink-900">{selected.subject}</p>
                  <p className="mt-2 text-sm leading-relaxed text-ink-700">{selected.description}</p>
                </div>
                <div className="grid gap-2 rounded-xl bg-ink-50 p-3 text-sm text-ink-700">
                  <p>
                    <span className="font-semibold text-ink-900">Category:</span> {selected.category}
                  </p>
                  <p>
                    <span className="font-semibold text-ink-900">Requester:</span>{" "}
                    {selected.customer_name || selected.customer_email}
                  </p>
                  <p>
                    <span className="font-semibold text-ink-900">Assigned:</span>{" "}
                    {selected.assigned_agent || "Unassigned"}
                  </p>
                </div>
                {(user?.role === "admin" || user?.role === "support_agent") && (
                  <div className="flex flex-wrap gap-2">
                    {["In Progress", "Resolved", "Closed"].map((s) => (
                      <button
                        key={s}
                        className="btn-secondary"
                        onClick={() => void updateStatus(selected, s)}
                      >
                        Mark {s}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <EmptyState title="Select a ticket" body="Choose a row to inspect details and actions." />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
