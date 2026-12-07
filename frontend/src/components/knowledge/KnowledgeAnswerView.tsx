
import { useState, type ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Check, Copy } from "lucide-react";

interface KnowledgeAnswerViewProps {
  content: string;
}

function CodeBlock({
  code,
  language,
}: {
  code: string;
  language: string;
}) {
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="my-4 overflow-hidden rounded-xl border border-[var(--glass-border)] bg-[var(--background)]">
      <div className="flex items-center justify-between border-b border-[var(--glass-border)] bg-[var(--surface-raised)] px-4 py-2">
        <span className="text-xs font-medium text-[var(--primary)]">
          {language || "Code"}
        </span>

        <button
          type="button"
          onClick={handleCopy}
          className="flex items-center gap-2 text-xs text-[var(--text-secondary)] hover:text-[var(--primary)]"
        >
          {copied ? (
            <Check size={14} />
          ) : (
            <Copy size={14} />
          )}
          {copied ? "Copied" : "Copy"}
        </button>
      </div>

      <pre className="overflow-x-auto p-4 text-sm leading-6">
        <code className="font-mono text-[var(--text-primary)]">
          {code}
        </code>
      </pre>
    </div>
  );
}

function getNodeText(node: ReactNode): string {
  if (typeof node === "string" || typeof node === "number") {
    return String(node);
  }

  if (Array.isArray(node)) {
    return node.map(getNodeText).join("");
  }

  if (node && typeof node === "object" && "props" in node) {
    const element = node as React.ReactElement<{
      children?: ReactNode;
    }>;
    return getNodeText(element.props.children);
  }

  return "";
}

export default function KnowledgeAnswerView({
  content,
}: KnowledgeAnswerViewProps) {
  return (
    <div className="min-w-0 text-sm leading-7 text-[var(--text-secondary)]">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => (
            <h1 className="mb-4 text-xl font-bold text-[var(--text-primary)]">
              {children}
            </h1>
          ),

          h2: ({ children }) => (
            <h2 className="mb-3 mt-5 text-lg font-semibold text-[var(--text-primary)]">
              {children}
            </h2>
          ),

          h3: ({ children }) => (
            <h3 className="mb-2 mt-4 font-semibold text-[var(--text-primary)]">
              {children}
            </h3>
          ),

          p: ({ children }) => (
            <p className="my-3 leading-7">{children}</p>
          ),

          ul: ({ children }) => (
            <ul className="my-3 list-disc space-y-1 pl-6">
              {children}
            </ul>
          ),

          ol: ({ children }) => (
            <ol className="my-3 list-decimal space-y-1 pl-6">
              {children}
            </ol>
          ),

          pre: ({ children }) => {
            const child = Array.isArray(children)
              ? children[0]
              : children;

            if (
              child &&
              typeof child === "object" &&
              "props" in child
            ) {
              const element = child as React.ReactElement<{
                className?: string;
                children?: ReactNode;
              }>;

              const language =
                element.props.className
                  ?.replace("language-", "") ?? "Code";

              return (
                <CodeBlock
                  language={language}
                  code={getNodeText(element.props.children).replace(/\n$/, "")}
                />
              );
            }

            return (
              <CodeBlock
                language="Code"
                code={getNodeText(children)}
              />
            );
          },

          code: ({ children, className }) => (
            <code
              className={
                className ??
                "rounded bg-[var(--surface-hover)] px-1.5 py-0.5 font-mono text-[var(--primary)]"
              }
            >
              {children}
            </code>
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
