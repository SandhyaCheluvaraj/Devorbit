
import { useState } from "react";
import {
  Globe,
  LoaderCircle,
  Send,
} from "lucide-react";

import {
  askWebpage,
  type KnowledgeAnswer,
} from "@/services/knowledgeApi";
import KnowledgeAnswerView from "@/components/knowledge/KnowledgeAnswerView";
export default function WebpageQuestion() {
  const [url, setUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [saveToKb, setSaveToKb] = useState(false);

  const [answer, setAnswer] = useState<KnowledgeAnswer | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!url.trim() || !question.trim() || loading) {
      return;
    }

    setLoading(true);
    setError(null);
    setAnswer(null);

    try {
      const result = await askWebpage(
        url.trim(),
        question.trim(),
        saveToKb
      );

      setAnswer(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to process webpage."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="rounded-2xl border border-[var(--glass-border)] bg-[var(--glass-background)] p-6 backdrop-blur-xl">
      <div className="mb-5 flex items-center gap-3">
        <Globe className="h-5 w-5 text-[var(--primary)]" />

        <div>
          <h2 className="text-lg font-semibold">
            Ask from a Webpage
          </h2>

          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Enter a webpage URL and ask a question.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="url"
          required
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          placeholder="https://www.w3schools.com/python/..."
          className="w-full rounded-xl border border-[var(--glass-border)] bg-[var(--surface-raised)] p-4 text-sm outline-none focus:border-[var(--primary)]"
        />

        <textarea
          required
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="What does this page explain?"
          rows={3}
          className="w-full resize-y rounded-xl border border-[var(--glass-border)] bg-[var(--surface-raised)] p-4 text-sm outline-none focus:border-[var(--primary)]"
        />

        <label className="flex items-center gap-3 text-sm text-[var(--text-secondary)]">
          <input
            type="checkbox"
            checked={saveToKb}
            onChange={(event) => setSaveToKb(event.target.checked)}
            className="accent-[var(--primary)]"
          />

          Save this webpage to my Knowledge Base
        </label>

        <button
          type="submit"
          disabled={loading || !url.trim() || !question.trim()}
          className="inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-semibold text-black transition-opacity hover:opacity-90 disabled:opacity-50"
        >
          {loading ? (
            <LoaderCircle className="h-4 w-4 animate-spin" />
          ) : (
            <Send className="h-4 w-4" />
          )}

          {loading ? "Processing..." : "Ask Webpage"}
        </button>
      </form>

      {error && (
        <p role="alert" className="mt-5 text-sm text-red-400">
          {error}
        </p>
      )}

      
        {answer && (
        <div className="mt-6 rounded-xl border border-[var(--glass-border)] bg-[var(--surface-raised)] p-5">
            <h3 className="mb-3 font-semibold">Answer</h3>

            <KnowledgeAnswerView content={answer.answer} />

            <p className="mt-4 text-xs text-[var(--text-muted)]">
            Source: {answer.source_title}
            {answer.saved ? " · Saved to Knowledge Base" : " · Temporary"}
            </p>
        </div>
        )}

    </section>
  );
}
