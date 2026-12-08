import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { EvaluationRun } from "../types";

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

  return (
    <div className="space-y-4 p-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">AI Evaluation</h2>
        <p className="text-sm text-slate-500">
          Automated metrics from the synthetic dataset. Scores are calculated from real runs, not hardcoded.
        </p>
      </div>
      <div className="flex flex-wrap items-end gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4">
        <label className="text-sm">
          Top-K
          <input
            type="number"
            className="mt-1 block w-24 rounded border border-slate-300 px-2 py-1"
            value={topK}
            onChange={(e) => setTopK(Number(e.target.value))}
          />
        </label>
        <label className="text-sm">
          Threshold
          <input
            type="number"
            step="0.05"
            className="mt-1 block w-24 rounded border border-slate-300 px-2 py-1"
            value={threshold}
            onChange={(e) => setThreshold(Number(e.target.value))}
          />
        </label>
        <label className="text-sm">
          Limit
          <input
            type="number"
            className="mt-1 block w-24 rounded border border-slate-300 px-2 py-1"
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
          />
        </label>
        <button
          onClick={() => void runEval()}
          disabled={busy}
          className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {busy ? "Running..." : "Run evaluation"}
        </button>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div className="overflow-hidden rounded-xl border border-slate-200">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-slate-50 text-slate-500">
            <tr>
              <th className="px-3 py-2">Run</th>
              <th className="px-3 py-2">Correct</th>
              <th className="px-3 py-2">Failed</th>
              <th className="px-3 py-2">Retrieval</th>
              <th className="px-3 py-2">Faithfulness</th>
              <th className="px-3 py-2">Tools</th>
              <th className="px-3 py-2">Escalation</th>
              <th className="px-3 py-2">Latency</th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.id} className="border-t border-slate-100">
                <td className="px-3 py-2">
                  <div className="font-medium text-slate-800">{run.run_name}</div>
                  <div className="text-xs text-slate-500">{new Date(run.created_at).toLocaleString()}</div>
                </td>
                <td className="px-3 py-2">
                  {run.correct_answers}/{run.total_questions}
                </td>
                <td className="px-3 py-2">{run.failed_answers}</td>
                <td className="px-3 py-2">{(run.retrieval_hit_rate * 100).toFixed(1)}%</td>
                <td className="px-3 py-2">{(run.faithfulness_score * 100).toFixed(1)}%</td>
                <td className="px-3 py-2">{(run.tool_success_rate * 100).toFixed(1)}%</td>
                <td className="px-3 py-2">{(run.escalation_accuracy * 100).toFixed(1)}%</td>
                <td className="px-3 py-2">{run.avg_latency_ms.toFixed(0)} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
