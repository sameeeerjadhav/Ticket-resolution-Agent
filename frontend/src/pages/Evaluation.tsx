import { useEffect, useState } from "react";
import { Play } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { EvaluationRun } from "../types";
import { Badge, EmptyState, PageHeader } from "../components/ui";

export default function Evaluation() {
  const { token } = useAuth();
  const [runs, setRuns] = useState<EvaluationRun[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [topK, setTopK] = useState(5);
  const [threshold, setThreshold] = useState(0.35);
  const [limit, setLimit] = useState(20);

  async function load() {
    if (!token) return;
    setRuns(await api.evaluationResults(token));
  }

  useEffect(() => {
    void load().catch((err) => setError(err instanceof Error ? err.message : "Load failed"));
  }, [token]);

  async function runEval() {
    if (!token) return;
    setBusy(true);
    setError("");
    try {
      await api.runEvaluation(token, {
        run_name: `ui-run-k${topK}-t${threshold}`,
        top_k: topK,
        similarity_threshold: threshold,
        limit,
        prompt_version: "v1",
      });
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed");
    } finally {
      setBusy(false);
    }
  }

  const latest = runs[0];

  return (
    <div className="flex h-full flex-col">
      <PageHeader
        title="AI Evaluation"
        subtitle="Computed metrics from the synthetic dataset — not hardcoded scores"
        actions={<Badge tone="blue">{runs.length} runs</Badge>}
      />

      <div className="space-y-4 p-6">
        <div className="rounded-2xl border border-ink-100 bg-gradient-to-br from-white to-brand-50/40 p-5">
          <div className="flex flex-wrap items-end gap-4">
            <label className="text-sm font-semibold text-ink-700">
              Top-K
              <input
                type="number"
                className="field mt-1.5 w-28"
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
              />
            </label>
            <label className="text-sm font-semibold text-ink-700">
              Threshold
              <input
                type="number"
                step="0.05"
                className="field mt-1.5 w-28"
                value={threshold}
                onChange={(e) => setThreshold(Number(e.target.value))}
              />
            </label>
            <label className="text-sm font-semibold text-ink-700">
              Limit
              <input
                type="number"
                className="field mt-1.5 w-28"
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
              />
            </label>
            <button onClick={() => void runEval()} disabled={busy} className="btn-primary">
              <Play size={16} />
              {busy ? "Running evaluation…" : "Run evaluation"}
            </button>
          </div>
        </div>

        {error && (
          <p className="rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
            {error}
          </p>
        )}

        {latest && (
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {[
              ["Correct", `${latest.correct_answers}/${latest.total_questions}`],
              ["Retrieval", `${(latest.retrieval_hit_rate * 100).toFixed(1)}%`],
              ["Faithfulness", `${(latest.faithfulness_score * 100).toFixed(1)}%`],
              ["Latency", `${latest.avg_latency_ms.toFixed(0)} ms`],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border border-ink-100 bg-white p-4">
                <p className="stat-label">{label}</p>
                <p className="mt-2 font-display text-2xl font-semibold text-ink-900">{value}</p>
              </div>
            ))}
          </div>
        )}

        <div className="overflow-hidden rounded-2xl border border-ink-100 bg-white">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-ink-50 text-ink-500">
              <tr>
                <th className="px-4 py-3 font-semibold">Run</th>
                <th className="px-4 py-3 font-semibold">Correct</th>
                <th className="px-4 py-3 font-semibold">Failed</th>
                <th className="px-4 py-3 font-semibold">Retrieval</th>
                <th className="px-4 py-3 font-semibold">Faithfulness</th>
                <th className="px-4 py-3 font-semibold">Tools</th>
                <th className="px-4 py-3 font-semibold">Escalation</th>
                <th className="px-4 py-3 font-semibold">Latency</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr key={run.id} className="border-t border-ink-100">
                  <td className="px-4 py-3">
                    <div className="font-semibold text-ink-900">{run.run_name}</div>
                    <div className="text-xs text-ink-500">
                      {new Date(run.created_at).toLocaleString()}
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    {run.correct_answers}/{run.total_questions}
                  </td>
                  <td className="px-4 py-3">{run.failed_answers}</td>
                  <td className="px-4 py-3">{(run.retrieval_hit_rate * 100).toFixed(1)}%</td>
                  <td className="px-4 py-3">{(run.faithfulness_score * 100).toFixed(1)}%</td>
                  <td className="px-4 py-3">{(run.tool_success_rate * 100).toFixed(1)}%</td>
                  <td className="px-4 py-3">{(run.escalation_accuracy * 100).toFixed(1)}%</td>
                  <td className="px-4 py-3">{run.avg_latency_ms.toFixed(0)} ms</td>
                </tr>
              ))}
            </tbody>
          </table>
          {runs.length === 0 && (
            <div className="p-4">
              <EmptyState
                title="No evaluation runs yet"
                body="Configure Top-K / threshold and run the suite to populate metrics."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
