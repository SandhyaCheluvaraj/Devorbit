
import { useState } from "react";
import {
  Upload,
  FileText,
  LoaderCircle,
  CheckCircle,
} from "lucide-react";

import {
  uploadKnowledgePdf,
  uploadKnowledgeNote,
} from "@/services/knowledgeApi";

interface DocumentUploadProps {
  onUploaded: (sourceId: string) => Promise<void>;
}

export default function DocumentUpload({
  onUploaded,
}: DocumentUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const selectedFile = event.target.files?.[0];

    setError(null);
    setSuccess(null);
    setFile(null);

    if (!selectedFile) return;

    const extension = selectedFile.name
      .split(".")
      .pop()
      ?.toLowerCase();

    if (extension !== "pdf" && extension !== "txt") {
      setError("Only PDF and TXT files are supported.");
      return;
    }

    const maxSize =
      extension === "pdf" ? 20_000_000 : 2_000_000;

    if (selectedFile.size > maxSize) {
      setError(
        `File exceeds the ${extension === "pdf" ? 20 : 2} MB limit.`
      );
      return;
    }

    setFile(selectedFile);
  }

  async function handleUpload() {
    if (!file || uploading) return;

    setUploading(true);
    setError(null);
    setSuccess(null);

    try {
      const isPdf = file.name.toLowerCase().endsWith(".pdf");

      const result = isPdf
        ? await uploadKnowledgePdf(file, true)
        : await uploadKnowledgeNote(file, true);

      setSuccess(`${result.title} uploaded successfully.`);
      setFile(null);

      await onUploaded(result.source_id);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to upload document."
      );
    } finally {
      setUploading(false);
    }
  }

  return (
    <section className="rounded-2xl border border-[var(--glass-border)] bg-[var(--glass-background)] p-6 backdrop-blur-xl">
      <div className="mb-5 flex items-center gap-3">
        <Upload className="h-5 w-5 text-[var(--primary)]" />

        <div>
          <h2 className="text-lg font-semibold">
            Upload Document
          </h2>

          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Add PDF documents and notes to your Knowledge Base.
          </p>
        </div>
      </div>

      <label
        className={`flex flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed border-[var(--glass-border)] bg-[var(--surface-raised)] p-8 transition-colors ${
          uploading
            ? "cursor-not-allowed opacity-50"
            : "cursor-pointer hover:border-[var(--primary)]"
        }`}
      >
        <Upload className="h-8 w-8 text-[var(--primary)]" />

        <span className="text-sm font-medium">
          Click to select a document
        </span>

        <span className="text-xs text-[var(--text-muted)]">
          PDF up to 20 MB · TXT up to 2 MB
        </span>

        <input
          type="file"
          accept=".pdf,.txt"
          disabled={uploading}
          className="hidden"
          onChange={(event) => {
            handleFileChange(event);
            event.target.value = "";
          }}
        />
      </label>

      {file && (
        <div className="mt-4 flex items-center gap-3 rounded-xl border border-[var(--glass-border)] p-4">
          <FileText className="h-5 w-5 shrink-0 text-[var(--primary)]" />

          <div className="min-w-0">
            <p className="truncate text-sm font-medium">
              {file.name}
            </p>

            <p className="text-xs text-[var(--text-muted)]">
              {(file.size / 1024).toFixed(1)} KB
            </p>
          </div>
        </div>
      )}

      <button
        type="button"
        onClick={handleUpload}
        disabled={!file || uploading}
        className="mt-4 inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-semibold text-black transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {uploading ? (
          <LoaderCircle className="h-4 w-4 animate-spin" />
        ) : (
          <Upload className="h-4 w-4" />
        )}

        {uploading ? "Processing document..." : "Upload Document"}
      </button>

      {uploading && (
        <p role="status" className="mt-3 text-xs text-[var(--text-muted)]">
          Processing may take a few moments depending on the
          document size.
        </p>
      )}

      {error && (
        <p role="alert" className="mt-4 text-sm text-red-400">
          {error}
        </p>
      )}

      {success && (
        <div role="status" className="mt-4 flex items-center gap-2 text-sm text-green-400">
          <CheckCircle className="h-4 w-4 shrink-0" />
          {success}
        </div>
      )}
    </section>
  );
}
