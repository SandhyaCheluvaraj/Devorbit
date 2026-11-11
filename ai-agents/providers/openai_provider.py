
from typing import Any

from openai import OpenAI

from config import ProviderConfig
from providers.base import BaseProvider

import json
from agents.models import AgentDecision, FinalResponse, ToolCall
from providers.tool_schemas import TOOL_SCHEMAS

class OpenAIProvider(BaseProvider):
    """Cloud LLM provider using the OpenAI API."""

    def __init__(self, config: ProviderConfig):
        if config.provider != "openai":
            raise ValueError(
                "OpenAIProvider requires provider='openai'"
            )

        if not config.api_key:
            raise ValueError(
                "OpenAI API key is required"
            )

        self.model = config.model

        self.client = OpenAI(
            api_key=config.api_key,
            timeout=30.0,
            max_retries=2,
        )

    def _build_messages(
        self,
        user_input: str,
        history: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Convert agent history into OpenAI messages."""

        messages = [
            {
                "role": "system",
                "content": (
                    "You are DevOrbit's AI assistant. "
                    "Use available tools when appropriate."
                ),
            },
            {
                "role": "user",
                "content": user_input,
            },
        ]

        for entry in history:
            if entry["type"] not in {
                "tool_result",
                "tool_error",
            }:
                continue

            call_id = entry.get("call_id")

            # MockProvider doesn't require OpenAI history
            if not call_id:
                continue

            tool_name = entry["tool"]
            arguments = entry["arguments"]

            # Reconstruct the assistant's tool request
            messages.append({
                "role": "assistant",
                "tool_calls": [
                    {
                        "id": call_id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": json.dumps(arguments),
                        },
                    }
                ],
            })

            # Attach the corresponding execution result
            if entry["type"] == "tool_result":
                content = json.dumps(entry["result"])
            else:
                content = json.dumps({
                    "error": entry["error"],
                })

            messages.append({
                "role": "tool",
                "tool_call_id": call_id,
                "content": content,
            })

        return messages

    def decide_next(
        self,
        user_input: str,
        history: list[dict[str, Any]],
    ) -> AgentDecision:
        """Return a structured decision from OpenAI."""

        messages = self._build_messages(
            user_input=user_input,
            history=history,
        )
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
            parallel_tool_calls=False,
        )

        message = response.choices[0].message

        # Model requested a tool
        if message.tool_calls:
            if len(message.tool_calls) != 1:
                raise ValueError(
                    "Expected exactly one OpenAI tool call"
                )

            tool_call = message.tool_calls[0]

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )
            except (json.JSONDecodeError, TypeError) as error:
                raise ValueError(
                    "OpenAI returned invalid tool arguments"
                ) from error

            if not isinstance(arguments, dict):
                raise ValueError(
                    "Tool arguments must be a JSON object"
                )

            return ToolCall(
                tool=tool_call.function.name,
                arguments=arguments,
                call_id=tool_call.id,
            )

        # Model returned a final answer
        if not message.content:
            raise ValueError(
                "OpenAI returned an empty response"
            )

        return FinalResponse(
            content=message.content
        )
