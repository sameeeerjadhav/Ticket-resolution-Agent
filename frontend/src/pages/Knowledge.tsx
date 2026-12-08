import { useEffect, useState } from "react";
import { Upload } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { KnowledgeDocument } from "../types";

export default function Knowledge() {
  const { token } = useAuth();
  const [docs, setDocs] = useState<KnowledgeDocument[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function load() {
    if (!token) return;
    setDocs(await api.knowledge(token));
  }

  useEffect(() => {
    void load().catch((err) => setError(err instanceof Error ? err.message : "Load failed"));
  }, [token]);

  async function onUpload(file: File | null) {
    if (!token || !file) return;
    setBusy(true);
    setError("");
    try {
      await api.uploadKnowledge(token, file);
      setMessage(`Indexed ${file.name}`);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  async function onDelete(id: number) {
    if (!token) return;
    await api.deleteKnowledge(token, id);
    await load();
  }

  async function onReindex() {
    if (!token) return;
    setBusy(true);
    try {
      const result = await api.reindexKnowledge(token);
      setMessage(`Re-indexed ${result.indexed_count} documents`);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reindex failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-4 p-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">Knowledge Base</h2>
          <p className="text-sm text-slate-500">Upload, index, and manage support documents</p>
        </div>
        <div className="flex gap-2">
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white">
            <Upload size={16} /> Upload
            <input
              type="file"
              className="hidden"
              accept=".pdf,.txt,.md,.docx,.markdown"
              onChange={(e) => void onUpload(e.target.files?.[0] || null)}
            />
          </label>
          <button
            onClick={() => void onReindex()}
            disabled={busy}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
          >
            Re-index
          </button>
        </div>
      </div>
      {message && <p className="text-sm text-emerald-700">{message}</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div className="overflow-hidden rounded-xl border border-slate-200">
        <table className="min-w-full text-left text-sm">
          <thead className="bg-slate-50 text-slate-500">
            <tr>
              <th className="px-3 py-2">Filename</th>
              <th className="px-3 py-2">Type</th>
              <th className="px-3 py-2">Chunks</th>
              <th className="px-3 py-2">Status</th>
              <th className="px-3 py-2">Uploaded</th>
              <th className="px-3 py-2" />
            </tr>
          </thead>
          <tbody>
            {docs.map((doc) => (
              <tr key={doc.id} className="border-t border-slate-100">
                <td className="px-3 py-2 font-medium text-slate-800">{doc.filename}</td>
                <td className="px-3 py-2">{doc.file_type}</td>
                <td className="px-3 py-2">{doc.chunk_count}</td>
                <td className="px-3 py-2">{doc.status}</td>
                <td className="px-3 py-2">{new Date(doc.uploaded_at).toLocaleString()}</td>
                <td className="px-3 py-2 text-right">
                  <button
                    className="text-xs text-red-600 hover:underline"
                    onClick={() => void onDelete(doc.id)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
