import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { Ticket } from "../types";

const priorityColor: Record<string, string> = {
  Low: "bg-slate-100 text-slate-700",
  Medium: "bg-blue-100 text-blue-700",
  High: "bg-amber-100 text-amber-800",
  Critical: "bg-red-100 text-red-700",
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
      setTickets(await api.tickets(token, params));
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
    <div className="space-y-4 p-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">Ticket Management</h2>
        <p className="text-sm text-slate-500">Search, filter, and update support tickets</p>
      </div>
      <div className="flex flex-wrap gap-2">
        <input
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          placeholder="Search subject or ticket #"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          <option value="">All statuses</option>
          {["Open", "In Progress", "Resolved", "Escalated", "Closed"].map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <button
          onClick={() => void load()}
          className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white"
        >
          Apply
        </button>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="overflow-hidden rounded-xl border border-slate-200">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="px-3 py-2">Ticket</th>
                <th className="px-3 py-2">Subject</th>
                <th className="px-3 py-2">Priority</th>
                <th className="px-3 py-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {tickets.map((ticket) => (
                <tr
                  key={ticket.id}
                  className="cursor-pointer border-t border-slate-100 hover:bg-brand-50"
                  onClick={() => setSelected(ticket)}
                >
                  <td className="px-3 py-2 font-medium text-slate-800">{ticket.ticket_number}</td>
                  <td className="px-3 py-2">{ticket.subject}</td>
                  <td className="px-3 py-2">
                    <span className={`rounded-full px-2 py-0.5 text-xs ${priorityColor[ticket.priority]}`}>
                      {ticket.priority}
                    </span>
                  </td>
                  <td className="px-3 py-2">{ticket.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="rounded-xl border border-slate-200 p-4">
          {selected ? (
            <div className="space-y-3 text-sm">
              <h3 className="text-base font-semibold text-slate-900">{selected.ticket_number}</h3>
              <p className="font-medium">{selected.subject}</p>
              <p className="text-slate-600">{selected.description}</p>
              <p>Category: {selected.category}</p>
              <p>Customer: {selected.customer_name || selected.customer_email}</p>
              <p>Assigned: {selected.assigned_agent || "Unassigned"}</p>
              {(user?.role === "admin" || user?.role === "support_agent") && (
                <div className="flex flex-wrap gap-2 pt-2">
                  {["In Progress", "Resolved", "Closed"].map((s) => (
                    <button
                      key={s}
                      className="rounded-md border border-slate-300 px-3 py-1.5 text-xs hover:bg-slate-50"
                      onClick={() => void updateStatus(selected, s)}
                    >
                      Mark {s}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <p className="text-sm text-slate-500">Select a ticket to view details.</p>
          )}
        </div>
      </div>
    </div>
  );
}
