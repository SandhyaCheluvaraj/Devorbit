
import { useEffect, useState } from "react";
import {
  BookOpen,
  FileText,
  Globe,
  LoaderCircle,
  Send,
} from "lucide-react";

import {
  askSavedSource,
  getKnowledgeSources,
  type KnowledgeAnswer,
  type KnowledgeSource,
} from "@/services/knowledgeApi";
import WebpageQuestion from "@/components/knowledge/WebpageQuestion";
import DocumentUpload from "@/components/knowledge/DocumentUpload";
import KnowledgeAnswerView from "@/components/knowledge/KnowledgeAnswerView";
export default function KnowledgeAgent() {
  const [sources, setSources] = useState<KnowledgeSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [selectedSourceId, setSelectedSourceId] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<KnowledgeAnswer | null>(null);
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadSources() {
      try {
        const result = await getKnowledgeSources();

        if (!active) return;

        setSources(result);

        if (result.length > 0) {
          setSelectedSourceId(result[0].id);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load knowledge sources."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadSources();

    return () => {
      active = false;
    };
  }, []);

  async function handleDocumentUploaded(sourceId: string) {
    const result = await getKnowledgeSources();

    setSources(result);
    setSelectedSourceId(sourceId);
    setAnswer(null);
    setAskError(null);
    setError(null);
  }
  async function handleAsk(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!selectedSourceId || !question.trim() || asking) {
      return;
    }

    setAsking(true);
    setAskError(null);
    setAnswer(null);

    try {
      const result = await askSavedSource(
        selectedSourceId,
        question.trim()
      );

      setAnswer(result);
    } catch (err) {
      setAskError(
        err instanceof Error
          ? err.message
          : "Unable to answer your question."
      );
    } finally {
      setAsking(false);
    }
  }

  return (
    <main className="min-h-full p-8 text-[var(--text-primary)]">
      <div className="mx-auto max-w-6xl space-y-8">
        <header className="flex items-center gap-3">
          <div className="rounded-xl bg-[var(--primary-soft)] p-3">
            <BookOpen className="h-6 w-6 text-[var(--primary)]" />
          </div>

          <div>
            <h1 className="text-3xl font-semibold tracking-tight">
              Knowledge Agent
            </h1>

            <p className="mt-1 text-sm text-[var(--text-secondary)]">
              Ask questions using your saved knowledge.
            </p>
          </div>
        </header>
        <fieldset disabled={asking}>
          <DocumentUpload onUploaded={handleDocumentUploaded} />
        </fieldset>
        <section className="rounded-2xl border border-[var(--glass-border)] bg-[var(--glass-background)] p-6 backdrop-blur-xl">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-lg font-semibold">
              Your Knowledge Base
            </h2>

            <span className="rounded-full border border-[var(--glass-border)] px-3 py-1 text-xs text-[var(--text-secondary)]">
              {sources.length} sources
            </span>
          </div>

          {loading && (
            <div className="flex items-center gap-2 py-8">
              <LoaderCircle className="h-5 w-5 animate-spin" />
              Loading knowledge...
            </div>
          )}

          {error && (
            <p className="py-6 text-sm text-red-400">{error}</p>
          )}

          {!loading && !error && sources.length === 0 && (
            <p className="py-8 text-sm text-[var(--text-secondary)]">
              No saved sources yet.
            </p>
          )}

          {!loading && !error && sources.length > 0 && (
            <div className="grid gap-3 md:grid-cols-2">
              {sources.map((source) => {
                const selected = selectedSourceId === source.id;
                const Icon =
                  source.source_type === "webpage" ? Globe : FileText;

                return (
                  <button
                    key={source.id}
                    type="button"
                    disabled={asking}
                    onClick={() => {
                      setSelectedSourceId(source.id);
                      setAnswer(null);
                      setAskError(null);
                    }}
                    aria-pressed={selected}
                    className={`flex items-start gap-3 rounded-xl border p-4 text-left transition-colors ${
                      selected
                        ? "border-[var(--primary)] bg-[var(--primary-soft)]"
                        : "border-[var(--glass-border)] bg-[var(--surface-raised)] hover:bg-[var(--surface-hover)]"
                    }`}
                  >
                    <Icon className="mt-0.5 h-5 w-5 shrink-0 text-[var(--primary)]" />

                    <div className="min-w-0">
                      <p className="truncate font-medium">
                        {source.title}
                      </p>

                      <p className="mt-1 text-xs text-[var(--text-muted)]">
                        {source.source_type === "webpage"
                          ? "Webpage"
                          : source.source_type === "pdf"
                            ? "PDF document"
                            : "TXT note"}
                      </p>
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </section>

        <section className="rounded-2xl border border-[var(--glass-border)] bg-[var(--glass-background)] p-6 backdrop-blur-xl">
          <h2 className="text-lg font-semibold">
            Ask your Knowledge Agent
          </h2>

          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Select a source above and ask a question.
          </p>

          <form onSubmit={handleAsk} className="mt-5 space-y-4">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="What does super() do in Python?"
              rows={3}
              className="w-full resize-y rounded-xl border border-[var(--glass-border)] bg-[var(--surface-raised)] p-4 text-sm outline-none focus:border-[var(--primary)]"
            />

            <button
              type="submit"
              disabled={
                asking || !selectedSourceId || !question.trim()
              }
              className="inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-semibold text-black transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {asking ? (
                <LoaderCircle className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}

              {asking ? "Thinking..." : "Ask Question"}
            </button>
          </form>

          {askError && (
            <p role="alert" className="mt-5 text-sm text-red-400">
              {askError}
            </p>
          )}

          {answer && (
            <div className="mt-6 rounded-xl border border-[var(--glass-border)] bg-[var(--surface-raised)] p-5">
              <h3 className="mb-3 font-semibold">
                Answer
              </h3>

              <KnowledgeAnswerView content={answer.answer} />

              {answer.sources.length > 0 && (
                <div className="mt-5 border-t border-[var(--glass-border)] pt-4">
                  <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                    Retrieved sources
                  </p>

                  <div className="mt-3 flex flex-wrap gap-2">
                    
                    {answer.sources.map((source, index) => (
                      <div
                        key={`${source.source_id}-${source.chunk_index}`}
                        className="rounded-lg border border-[var(--glass-border)] px-3 py-2 text-xs text-[var(--text-secondary)]"
                      >
                        <p className="font-semibold text-[var(--primary)]">
                          Source {index + 1}
                        </p>

                        <p className="mt-1">
                          {source.title}
                        </p>

                        <p className="mt-1 text-[var(--text-muted)]">
                          {source.page_numbers?.length
                            ? `${source.page_numbers.length === 1 ? "Page" : "Pages"} ${source.page_numbers.join(", ")}`
                            : `Chunk ${source.chunk_index + 1}`}
                        </p>
                      </div>
                    ))}

                  </div>
                </div>
              )}
            </div>
          )}
        </section>
        <WebpageQuestion />
      </div>
    </main>
  );
}
