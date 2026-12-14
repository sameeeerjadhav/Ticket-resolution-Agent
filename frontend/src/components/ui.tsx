import type { ReactNode } from "react";

export function PageHeader({
  title,
  subtitle,
  actions,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-4 border-b border-ink-100 px-6 py-5">
      <div className="animate-fade-up">
        <h1 className="page-title">{title}</h1>
        {subtitle ? <p className="page-subtitle">{subtitle}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
    </div>
  );
}

export function Badge({
  children,
  tone = "neutral",
}: {
  children: ReactNode;
  tone?: "neutral" | "blue" | "amber" | "rose" | "mint";
}) {
  const tones = {
    neutral: "bg-ink-50 text-ink-700 border-ink-100",
    blue: "bg-brand-50 text-brand-700 border-brand-100",
    amber: "bg-soft-amber text-amber-800 border-amber-100",
    rose: "bg-soft-rose text-rose-700 border-rose-100",
    mint: "bg-soft-mint text-emerald-800 border-emerald-100",
  };
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-semibold ${tones[tone]}`}>
      {children}
    </span>
  );
}

export function EmptyState({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-2xl border border-dashed border-ink-100 bg-ink-50/60 px-6 py-10 text-center">
      <p className="font-display text-base font-semibold text-ink-900">{title}</p>
      <p className="mt-1 text-sm text-ink-500">{body}</p>
    </div>
  );
}
