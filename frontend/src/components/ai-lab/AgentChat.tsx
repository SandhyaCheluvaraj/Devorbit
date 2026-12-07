
import { useState, type FormEvent } from "react"
import { Send } from "lucide-react"
import ChatMessage, { type Message } from "./ChatMessage"
import type { ActivityEvent } from "./AgentActivity"
import { sendAgentMessage } from "../../services/agentApi"

type AgentChatProps = {
  onActivityChange: (events: ActivityEvent[]) => void
}
export default function AgentChat({ onActivityChange }: AgentChatProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)

  
    
    async function handleSubmit(
    event: FormEvent<HTMLFormElement>
    ) {
    event.preventDefault()

    const content = input.trim()
    if (!content || isLoading) return

    const userMessage: Message = {
        id: crypto.randomUUID(),
        role: "user",
        content,
    }

    setMessages((previous) => [...previous, userMessage])
    setInput("")
    setIsLoading(true)

    onActivityChange([
        {
        id: crypto.randomUUID(),
        title: "Request received",
        detail: content,
        },
    ])

    try {
        // Call the Python backend
        const result = await sendAgentMessage(content)

        // Display the agent's answer
        const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.response,
        }

        setMessages((previous) => [
        ...previous,
        assistantMessage,
        ])

        // Display real tool execution events
        onActivityChange(
        result.events.map((activityEvent) => ({
            id: crypto.randomUUID(),
            title: activityEvent.title,
            detail: activityEvent.detail,
        }))
        )
    } catch (error) {
        const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content:
            "Unable to connect to the agent. Please try again.",
        }

        setMessages((previous) => [
        ...previous,
        errorMessage,
        ])

        onActivityChange([
        {
            id: crypto.randomUUID(),
            title: "Request failed",
            detail:
            error instanceof Error
                ? error.message
                : "Unknown error",
        },
        ])
    } finally {
        setIsLoading(false)
    }
    }



  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div
        role="log"
        aria-label="Conversation"
        className="min-h-0 flex-1 space-y-5
          overflow-y-auto pb-6"
      >
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center
            justify-center gap-3 text-center"
          >
            <h2 className="text-xl font-semibold">
              What would you like to explore?
            </h2>

            <p className="max-w-sm text-sm
              text-[var(--color-text-secondary)]"
            >
              Ask questions, test tools, and explore
              intelligent agent workflows.
            </p>
          </div>
        ) : (
          messages.map((message) => (
            <ChatMessage
              key={message.id}
              message={message}
            />
          ))
        )}
      </div>

      <form
        onSubmit={handleSubmit}
        className="flex items-end gap-3 rounded-xl
          border border-white/10 bg-white/5 p-3"
      >
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Ask your agent anything..."
          aria-label="Message"
          rows={2}
          className="min-h-12 max-h-40 flex-1 resize-none
            bg-transparent text-sm outline-none
            placeholder:text-[var(--color-text-muted)]"
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault()
              event.currentTarget.form?.requestSubmit()
            }
          }}
        />

        <button
        type="submit"
        disabled={!input.trim() || isLoading}
        className="flex items-center justify-center rounded-xl bg-[var(--color-primary)] px-4 py-3 text-black transition-opacity disabled:cursor-not-allowed disabled:opacity-50"
        >
        {isLoading ? (
            <span className="text-xs">...</span>
        ) : (
            <Send size={18} />
        )}
        </button>
      </form>
    </div>
  )
}
