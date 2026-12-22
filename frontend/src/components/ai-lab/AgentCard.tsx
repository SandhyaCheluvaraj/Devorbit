
import type { ReactNode } from "react"
import { Link } from "react-router-dom"
import { ArrowUpRight } from "lucide-react"

type AgentCardProps = {
  title: string
  description: string
  icon: ReactNode
  tags: string[]
  to: string
  accent?: "champagne" | "blue"
}

export default function AgentCard({
  title,
  description,
  icon,
  tags,
  to,
  accent = "champagne",
}: AgentCardProps) {
  const isBlue = accent === "blue"

  return (
    <Link
      to={to}
      className={`group flex min-h-64 flex-col justify-between
        rounded-2xl border border-white/10
        ${isBlue ? "bg-[image:var(--glass-blue)]" : "bg-[var(--glass-background)]"}
        p-6 backdrop-blur-xl
        transition-all duration-300
        hover:-translate-y-1 hover:border-white/20`}
    >
      <div>
        <div
          className={`mb-5 flex size-12 items-center justify-center
            rounded-xl ${
              isBlue
                ? "bg-[var(--color-blue-soft)] text-[var(--color-primary)]"
                : "bg-[var(--color-primary-soft)] text-[var(--color-primary)]"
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
          "text-[var(--color-primary)]"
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
