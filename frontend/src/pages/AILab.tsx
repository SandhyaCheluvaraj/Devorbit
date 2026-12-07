
import { Bot, BookOpen, BrainCircuit } from "lucide-react"
import AgentCard from "../components/ai-lab/AgentCard"

export default function AILab() {
  return (
    <div className="mx-auto max-w-6xl space-y-8">
      <header className="flex items-start justify-between gap-6">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">
            AI Lab
          </h1>

          <p className="mt-2 text-[var(--color-text-secondary)]">
            Your space to build, experiment and explore
            intelligent agents.
          </p>
        </div>

        <div className="rounded-xl bg-[var(--color-primary-soft)] p-3">
          <BrainCircuit
            size={26}
            className="text-[var(--color-primary)]"
          />
        </div>
      </header>

      <section className="grid gap-5 md:grid-cols-2">
        <AgentCard
          title="General Agent"
          description="Experiment with AI tools, calculations,
            text analysis and multi-step agent execution."
          icon={<Bot size={24} />}
          tags={["Calculator", "Text Analyzer", "Tool Calling"]}
          to="/ai-lab/general"
        />

        <AgentCard
          title="Knowledge Agent"
          description="Ask questions from uploaded documents,
            notes and webpage content using retrieval."
          icon={<BookOpen size={24} />}
          tags={["Documents", "Web URLs", "RAG"]}
          to="/ai-lab/knowledge"
          accent="orange"
        />
      </section>
    </div>
  )
}
