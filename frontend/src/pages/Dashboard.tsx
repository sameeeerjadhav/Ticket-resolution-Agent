import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { DashboardStats } from "../types";

export default function Dashboard() {
  const { token } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [activity, setActivity] = useState<
    Array<{ id: string; type: string; description: string; timestamp: string }>
  >([]);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;
    Promise.all([api.dashboardStats(token), api.dashboardActivity(token)])
      .then(([s, a]) => {
        setStats(s);
        setActivity(a);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load"));
  }, [token]);

  const chartData = stats
    ? [
        { name: "Open", value: stats.open_tickets },
        { name: "Resolved", value: stats.resolved_tickets },
        { name: "Escalated", value: stats.escalated_tickets },
      ]
    : [];

  return (
    <div className="space-y-6 p-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">Admin Dashboard</h2>
        <p className="text-sm text-slate-500">Ticket volume, AI performance, and recent activity</p>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {stats && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["Total tickets", stats.total_tickets],
              ["Open tickets", stats.open_tickets],
              ["Resolved", stats.resolved_tickets],
              ["Escalated", stats.escalated_tickets],
              ["Resolution rate", `${(stats.resolution_rate * 100).toFixed(1)}%`],
              ["AI resolution rate", `${(stats.ai_resolution_rate * 100).toFixed(1)}%`],
              ["Avg response (ms)", stats.average_response_time_ms],
              ["Pending escalations", stats.pending_escalations],
            ].map(([label, value]) => (
              <div key={label as string} className="rounded-xl border border-slate-200 bg-white p-4">
                <p className="text-xs uppercase tracking-wide text-slate-500">{label}</p>
                <p className="mt-2 text-2xl font-semibold text-slate-900">{value}</p>
              </div>
            ))}
          </div>
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="h-72 rounded-xl border border-slate-200 p-4">
              <h3 className="mb-4 text-sm font-semibold text-slate-800">Ticket distribution</h3>
              <ResponsiveContainer width="100%" height="85%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#2563eb" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="rounded-xl border border-slate-200 p-4">
              <h3 className="mb-4 text-sm font-semibold text-slate-800">Recent activity</h3>
              <div className="space-y-3">
                {activity.map((item) => (
                  <div key={item.id} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                    <p className="font-medium text-slate-800">{item.description}</p>
                    <p className="text-xs text-slate-500">
                      {item.type} · {new Date(item.timestamp).toLocaleString()}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
