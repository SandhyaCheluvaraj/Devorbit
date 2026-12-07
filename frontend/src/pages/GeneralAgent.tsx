
import { ArrowLeft, Bot } from "lucide-react"
import { Link } from "react-router-dom"
import AgentChat from "../components/ai-lab/AgentChat"
import { useState } from "react"
import AgentActivity, {
  type ActivityEvent,
} from "../components/ai-lab/AgentActivity"

export default function GeneralAgent() {
  const [activityEvents, setActivityEvents] = useState<ActivityEvent[]>([])

  return (
    <div className="mx-auto flex h-full max-w-7xl flex-col gap-6">
      <header className="flex items-center gap-4">
        <Link
          to="/ai-lab"
          aria-label="Back to AI Lab"
          className="rounded-lg border border-white/10 p-2
            transition-colors hover:bg-white/5"
        >
          <ArrowLeft size={18} />
        </Link>

        <div className="flex size-12 items-center justify-center
          rounded-xl bg-[var(--color-primary-soft)]"
        >
          <Bot
            size={24}
            className="text-[var(--color-primary)]"
          />
        </div>

        <div>
          <h1 className="text-2xl font-semibold">
            General Agent
          </h1>
          <p className="text-sm text-[var(--color-text-secondary)]">
            Experiment with tools and intelligent workflows.
          </p>
        </div>
      </header>

      <div className="grid min-h-0 flex-1 gap-5 lg:grid-cols-3">
        <section className="flex min-h-[450px] flex-col rounded-2xl border border-white/10 bg-[var(--glass-background)] p-5 backdrop-blur-xl lg:col-span-2">
            <AgentChat onActivityChange={setActivityEvents} />
        </section>

        <aside
          className="rounded-2xl border border-white/10
            bg-[var(--glass-background)]
            p-5 backdrop-blur-xl"
        >
         <AgentActivity events={activityEvents} />
        </aside>
      </div>
    </div>
  )
}
