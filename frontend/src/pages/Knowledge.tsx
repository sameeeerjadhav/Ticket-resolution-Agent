import { useEffect, useState } from "react";
import { FileText, RefreshCw, Trash2, Upload } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../services/api";
import type { KnowledgeDocument } from "../types";
import { Badge, EmptyState, PageHeader } from "../components/ui";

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
    <div className="flex h-full flex-col">
      <PageHeader
        title="Knowledge Base"
        subtitle="Upload, index, and manage support documents for RAG"
        actions={
          <>
            <label className="btn-primary cursor-pointer">
              <Upload size={16} /> Upload
              <input
                type="file"
                className="hidden"
                accept=".pdf,.txt,.md,.docx,.markdown"
                onChange={(e) => void onUpload(e.target.files?.[0] || null)}
              />
            </label>
            <button onClick={() => void onReindex()} disabled={busy} className="btn-secondary">
              <RefreshCw size={16} className={busy ? "animate-spin" : ""} /> Re-index
            </button>
          </>
        }
      />

      <div className="space-y-4 p-6">
        {message && (
          <p className="rounded-xl border border-emerald-100 bg-soft-mint px-3 py-2 text-sm text-emerald-800">
            {message}
          </p>
        )}
        {error && (
          <p className="rounded-xl border border-rose-100 bg-soft-rose px-3 py-2 text-sm text-rose-700">
            {error}
          </p>
        )}

        <div className="grid gap-3 sm:grid-cols-3">
          <div className="rounded-2xl border border-ink-100 bg-white p-4">
            <p className="stat-label">Documents</p>
            <p className="mt-2 font-display text-3xl font-semibold text-ink-900">{docs.length}</p>
          </div>
          <div className="rounded-2xl border border-ink-100 bg-white p-4">
            <p className="stat-label">Total chunks</p>
            <p className="mt-2 font-display text-3xl font-semibold text-ink-900">
              {docs.reduce((sum, d) => sum + d.chunk_count, 0)}
            </p>
          </div>
          <div className="rounded-2xl border border-ink-100 bg-white p-4">
            <p className="stat-label">Indexed</p>
            <p className="mt-2 font-display text-3xl font-semibold text-ink-900">
              {docs.filter((d) => d.status === "indexed").length}
            </p>
          </div>
        </div>

        <div className="overflow-hidden rounded-2xl border border-ink-100 bg-white">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-ink-50 text-ink-500">
              <tr>
                <th className="px-4 py-3 font-semibold">Document</th>
                <th className="px-4 py-3 font-semibold">Type</th>
                <th className="px-4 py-3 font-semibold">Chunks</th>
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="px-4 py-3 font-semibold">Uploaded</th>
                <th className="px-4 py-3 font-semibold" />
              </tr>
            </thead>
            <tbody>
              {docs.map((doc) => (
                <tr key={doc.id} className="border-t border-ink-100">
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div className="rounded-lg bg-brand-50 p-2 text-brand-700">
                        <FileText size={14} />
                      </div>
                      <span className="font-medium text-ink-900">{doc.filename}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 uppercase text-ink-500">{doc.file_type}</td>
                  <td className="px-4 py-3 text-ink-700">{doc.chunk_count}</td>
                  <td className="px-4 py-3">
                    <Badge tone={doc.status === "indexed" ? "mint" : "amber"}>{doc.status}</Badge>
                  </td>
                  <td className="px-4 py-3 text-ink-500">
                    {new Date(doc.uploaded_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-semibold text-rose-700 hover:bg-soft-rose"
                      onClick={() => void onDelete(doc.id)}
                    >
                      <Trash2 size={13} /> Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {docs.length === 0 && (
            <div className="p-4">
              <EmptyState
                title="No documents indexed"
                body="Upload markdown, PDF, TXT, or DOCX files to build the knowledge base."
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
