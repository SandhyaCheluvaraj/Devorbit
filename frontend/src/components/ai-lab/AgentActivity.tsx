
import { Activity, CheckCircle2 } from "lucide-react"

export type ActivityEvent = {
  id: string
  title: string
  detail: string
}

type AgentActivityProps = {
  events: ActivityEvent[]
}

export default function AgentActivity({
  events,
}: AgentActivityProps) {
  return (
    <aside
      className="rounded-2xl border border-white/10
        bg-[var(--glass-background)]
        p-5 backdrop-blur-xl"
    >
      <div className="flex items-center gap-2">
        <Activity
          size={18}
          className="text-[var(--color-primary)]"
        />
        <h2 className="font-semibold">Agent Activity</h2>
      </div>

      {events.length === 0 ? (
        <p className="mt-6 text-sm text-[var(--color-text-secondary)]">
          Agent execution details will appear here.
        </p>
      ) : (
        <div className="mt-6 space-y-5">
          {events.map((event) => (
            <div key={event.id} className="flex gap-3">
              <CheckCircle2
                size={18}
                className="mt-0.5 shrink-0 text-[var(--color-primary)]"
              />

              <div className="min-w-0">
                <p className="text-sm font-medium">
                  {event.title}
                </p>
                <p className="mt-1 break-words text-xs
                  text-[var(--color-text-secondary)]"
                >
                  {event.detail}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </aside>
  )
}
