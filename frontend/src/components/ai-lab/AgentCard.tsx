
import type { ReactNode } from "react"
import { Link } from "react-router-dom"
import { ArrowUpRight } from "lucide-react"

type AgentCardProps = {
  title: string
  description: string
  icon: ReactNode
  tags: string[]
  to: string
  accent?: "teal" | "orange"
}

export default function AgentCard({
  title,
  description,
  icon,
  tags,
  to,
  accent = "teal",
}: AgentCardProps) {
  const isOrange = accent === "orange"

  return (
    <Link
      to={to}
      className="group flex min-h-64 flex-col justify-between
        rounded-2xl border border-white/10
        bg-[var(--glass-background)]
        p-6 backdrop-blur-xl
        transition-all duration-300
        hover:-translate-y-1 hover:border-white/20"
    >
      <div>
        <div
          className={`mb-5 flex size-12 items-center justify-center
            rounded-xl ${
              isOrange
                ? "bg-orange-400/10 text-orange-300"
                : "bg-emerald-400/10 text-emerald-300"
            }`}
        >
          {icon}
        </div>

        <h2 className="text-xl font-semibold">{title}</h2>

        <p className="mt-2 text-sm leading-6 text-[var(--color-text-secondary)]">
          {description}
        </p>

        <div className="mt-5 flex flex-wrap gap-2">
          {tags.map((tag) => (
            <span
              key={tag}
              className="rounded-full border border-white/10
                bg-white/5 px-3 py-1 text-xs
                text-[var(--color-text-secondary)]"
            >
              {tag}
            </span>
          ))}
        </div>
      </div>

      <div
        className={`mt-6 flex items-center gap-2 text-sm font-medium ${
          isOrange ? "text-orange-300" : "text-emerald-300"
        }`}
      >
        Open workspace
        <ArrowUpRight
          size={16}
          className="transition-transform group-hover:translate-x-1"
        />
      </div>
    </Link>
  )
}
