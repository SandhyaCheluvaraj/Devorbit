
import { Bot, UserRound } from "lucide-react"

export type Message = {
  id: string
  role: "user" | "assistant"
  content: string
}

type ChatMessageProps = {
  message: Message
}

export default function ChatMessage({
  message,
}: ChatMessageProps) {
  const isUser = message.role === "user"

  return (
    <div
      className={`flex gap-3 ${
        isUser ? "flex-row-reverse" : "flex-row"
      }`}
    >
      <div
        className={`flex size-9 shrink-0 items-center
          justify-center rounded-xl ${
            isUser
              ? "bg-white/10"
              : "bg-[var(--color-primary-soft)]"
          }`}
      >
        {isUser ? (
          <UserRound size={18} />
        ) : (
          <Bot
            size={18}
            className="text-[var(--color-primary)]"
          />
        )}
      </div>

      <div
        className={`max-w-[80%] whitespace-pre-wrap
          break-words rounded-2xl px-4 py-3
          text-sm leading-6 ${
            isUser
              ? "bg-[var(--color-surface-hover)]"
              : "border border-white/10 bg-white/5"
          }`}
      >
        {message.content}
      </div>
    </div>
  )
}
