
export type AgentExecutionEvent = {
  title: string
  detail: string
}

export type AgentChatResponse = {
  response: string
  events: AgentExecutionEvent[]
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000"

export async function sendAgentMessage(
  message: string
): Promise<AgentChatResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/agents/general/chat`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message }),
    }
  )

  if (!response.ok) {
    throw new Error(
      `Agent API request failed: ${response.status}`
    )
  }

  return response.json() as Promise<AgentChatResponse>
}
