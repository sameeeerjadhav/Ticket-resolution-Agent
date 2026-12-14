import { FormEvent, useState } from "react";
import { Navigate } from "react-router-dom";
import { ArrowRight, Bot, ShieldCheck, Sparkles, Tickets } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const demos = [
  { role: "Student", email: "customer@demo.example", password: "Customer123!" },
  { role: "Helpdesk Agent", email: "agent@demo.example", password: "Agent123!" },
  { role: "IT Admin", email: "admin@demo.example", password: "Admin123!" },
];

export default function Login() {
  const { login, user, loading } = useAuth();
  const [email, setEmail] = useState("customer@demo.example");
  const [password, setPassword] = useState("Customer123!");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (!loading && user) return <Navigate to="/chat" replace />;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await login(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="app-shell relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-24 top-10 h-72 w-72 rounded-full bg-brand-200/40 blur-3xl" />
        <div className="absolute bottom-0 right-0 h-80 w-80 rounded-full bg-brand-100/70 blur-3xl" />
      </div>

      <div className="relative mx-auto grid min-h-screen max-w-6xl items-center gap-8 px-4 py-10 lg:grid-cols-[1.1fr_0.9fr]">
        <section className="animate-fade-up px-2 lg:px-6">
          <div className="mb-8 inline-flex items-center gap-3">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-600 text-white shadow-lift">
              <Bot size={26} />
            </div>
            <div>
              <p className="font-display text-3xl font-semibold tracking-tight text-ink-900 md:text-4xl">
                Resolva
              </p>
              <p className="text-sm text-ink-500">Sanjivani University IT Helpdesk</p>
            </div>
          </div>

          <h1 className="max-w-xl font-display text-3xl font-semibold leading-tight tracking-tight text-ink-900 md:text-5xl">
            Sanjivani University IT support — clear answers, optional sources, human escalation.
          </h1>
          <p className="mt-4 max-w-lg text-base leading-relaxed text-ink-500 md:text-lg">
            Help students with SSO, Wi-Fi, LMS, fees, exams, and lab access — using retrieval,
            ticket tools, and measurable evaluation in one workspace.
          </p>

          <div className="mt-8 grid gap-3 sm:grid-cols-3">
            {[
              { icon: Sparkles, label: "Campus RAG", body: "Answers from IT knowledge docs" },
              { icon: Tickets, label: "Helpdesk tools", body: "Lookup, create, escalate tickets" },
              { icon: ShieldCheck, label: "Safe actions", body: "No invented campus policy" },
            ].map((item) => (
              <div key={item.label} className="rounded-2xl border border-ink-100 bg-white/70 p-4">
                <item.icon className="mb-3 text-brand-600" size={18} />
                <p className="text-sm font-semibold text-ink-900">{item.label}</p>
                <p className="mt-1 text-xs text-ink-500">{item.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="panel animate-fade-up rounded-[28px] p-6 md:p-8" style={{ animationDelay: "80ms" }}>
          <p className="font-display text-xl font-semibold text-ink-900">Sign in</p>
          <p className="mt-1 text-sm text-ink-500">Use a demo account to explore the workspace.</p>

          <form onSubmit={onSubmit} className="mt-6 space-y-4">
            <div>
              <label className="mb-1.5 block text-sm font-semibold text-ink-700">Email</label>
              <input
                className="field"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                type="email"
                required
              />
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-semibold text-ink-700">Password</label>
              <input
                className="field"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                type="password"
                required
              />
            </div>
            {error && (
              <p className="rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
                {error}
              </p>
            )}
            <button disabled={submitting} className="btn-primary w-full py-3">
              {submitting ? "Signing in..." : "Continue to workspace"}
              <ArrowRight size={16} />
            </button>
          </form>

          <div className="mt-6 space-y-2">
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-ink-500">
              Quick fill
            </p>
            {demos.map((demo) => (
              <button
                key={demo.role}
                type="button"
                className="flex w-full items-center justify-between rounded-xl border border-ink-100 bg-ink-50/70 px-3 py-2.5 text-left transition hover:border-brand-200 hover:bg-brand-50"
                onClick={() => {
                  setEmail(demo.email);
                  setPassword(demo.password);
                }}
              >
                <div>
                  <p className="text-sm font-semibold text-ink-900">{demo.role}</p>
                  <p className="text-xs text-ink-500">{demo.email}</p>
                </div>
                <span className="text-xs font-medium text-brand-700">Use</span>
              </button>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
