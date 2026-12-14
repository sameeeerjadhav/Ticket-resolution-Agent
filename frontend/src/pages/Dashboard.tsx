import { useEffect, useState } from "react";
import {
  Activity,
  Clock3,
  LifeBuoy,
  TicketCheck,
  Tickets,
  TriangleAlert,
} from "lucide-react";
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
import { Badge, PageHeader } from "../components/ui";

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

  const cards = stats
    ? [
        { label: "Total tickets", value: stats.total_tickets, icon: Tickets, tone: "blue" },
        { label: "Open", value: stats.open_tickets, icon: Activity, tone: "amber" },
        { label: "Resolved", value: stats.resolved_tickets, icon: TicketCheck, tone: "mint" },
        { label: "Escalated", value: stats.escalated_tickets, icon: TriangleAlert, tone: "rose" },
        {
          label: "Resolution rate",
          value: `${(stats.resolution_rate * 100).toFixed(1)}%`,
          icon: LifeBuoy,
          tone: "blue",
        },
        {
          label: "AI resolution",
          value: `${(stats.ai_resolution_rate * 100).toFixed(1)}%`,
          icon: Activity,
          tone: "mint",
        },
        {
          label: "Avg response",
          value: `${Math.round(stats.average_response_time_ms)} ms`,
          icon: Clock3,
          tone: "neutral",
        },
        {
          label: "Pending escalations",
          value: stats.pending_escalations,
          icon: TriangleAlert,
          tone: "amber",
        },
      ]
    : [];

  const toneBg: Record<string, string> = {
    blue: "bg-brand-50 text-brand-700",
    amber: "bg-soft-amber text-amber-800",
    mint: "bg-soft-mint text-emerald-800",
    rose: "bg-soft-rose text-rose-700",
    neutral: "bg-ink-50 text-ink-700",
  };

  return (
    <div className="flex h-full flex-col">
      <PageHeader
        title="Operations Dashboard"
        subtitle="Ticket volume, AI performance, and live support activity"
        actions={<Badge tone="blue">Live metrics</Badge>}
      />

      <div className="space-y-6 p-6">
        {error && (
          <p className="rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
            {error}
          </p>
        )}

        {stats && (
          <>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {cards.map((card, index) => (
                <div
                  key={card.label}
                  className="animate-fade-up rounded-2xl border border-ink-100 bg-white p-4"
                  style={{ animationDelay: `${index * 40}ms` }}
                >
                  <div className="flex items-start justify-between">
                    <p className="stat-label">{card.label}</p>
                    <div className={`rounded-xl p-2 ${toneBg[card.tone]}`}>
                      <card.icon size={16} />
                    </div>
                  </div>
                  <p className="mt-3 font-display text-3xl font-semibold tracking-tight text-ink-900">
                    {card.value}
                  </p>
                </div>
              ))}
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
              <div className="h-80 rounded-2xl border border-ink-100 bg-white p-5">
                <div className="mb-4 flex items-center justify-between">
                  <h3 className="font-display text-base font-semibold text-ink-900">
                    Ticket distribution
                  </h3>
                  <Badge tone="neutral">Current queue</Badge>
                </div>
                <ResponsiveContainer width="100%" height="85%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e8eef7" vertical={false} />
                    <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 12 }} axisLine={false} tickLine={false} />
                    <YAxis allowDecimals={false} tick={{ fill: "#64748b", fontSize: 12 }} axisLine={false} tickLine={false} />
                    <Tooltip
                      cursor={{ fill: "#eef5ff" }}
                      contentStyle={{
                        borderRadius: 12,
                        border: "1px solid #e8eef7",
                        boxShadow: "none",
                      }}
                    />
                    <Bar dataKey="value" fill="#245fe0" radius={[8, 8, 0, 0]} maxBarSize={48} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="rounded-2xl border border-ink-100 bg-white p-5">
                <div className="mb-4 flex items-center justify-between">
                  <h3 className="font-display text-base font-semibold text-ink-900">
                    Recent activity
                  </h3>
                  <Badge tone="blue">{activity.length} events</Badge>
                </div>
                <div className="space-y-3">
                  {activity.map((item) => (
                    <div
                      key={item.id}
                      className="rounded-xl border border-ink-100 bg-ink-50/60 px-3 py-3"
                    >
                      <div className="flex items-start justify-between gap-3">
                        <p className="text-sm font-medium text-ink-900">{item.description}</p>
                        <Badge tone={item.type === "escalation" ? "amber" : "neutral"}>
                          {item.type}
                        </Badge>
                      </div>
                      <p className="mt-1 text-xs text-ink-500">
                        {new Date(item.timestamp).toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
