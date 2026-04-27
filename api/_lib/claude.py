"""Thin wrapper around the Anthropic Python SDK.

The wrapper centralizes API key handling, model selection, and tool-use
response parsing so the orchestrator can stay focused on clinical logic.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

DEFAULT_MODEL = "claude-sonnet-4-6"


class ClaudeClient:
    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL) -> None:
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            if not self.api_key:
                raise RuntimeError(
                    "ANTHROPIC_API_KEY is not set; cannot call the Claude API."
                )
            from anthropic import Anthropic
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def call_with_tool(
        self,
        system: str,
        user_message: str,
        tool_name: str,
        tool_description: str,
        input_schema: Dict[str, Any],
        max_tokens: int = 2048,
    ) -> Dict[str, Any]:
        """Invoke the model with a tool definition and return the parsed
        tool input dict. Raises on malformed responses so callers can
        decide how to recover."""
        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            tools=[
                {
                    "name": tool_name,
                    "description": tool_description,
                    "input_schema": input_schema,
                }
            ],
            tool_choice={"type": "tool", "name": tool_name},
            messages=[{"role": "user", "content": user_message}],
        )

        for block in response.content:
            if getattr(block, "type", None) == "tool_use" and block.name == tool_name:
                return dict(block.input)

        raise RuntimeError(
            f"Model did not invoke tool '{tool_name}'. "
            f"Stop reason={response.stop_reason}"
        )
