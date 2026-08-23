"""
Groq LLM Provider Implementation.
Uses Groq's OpenAI-compatible Chat Completions API with function/tool calling.
Reads GROQ_API_KEY strictly from environment variable or explicit parameter.
"""

import os
import json
import httpx
import logging
from typing import List, Dict, Any, Optional

from agent.llm.base import BaseLLMProvider, LLMMessage, ToolDefinition, LLMResponse

logger = logging.getLogger("prysm.llm.groq")


class GroqProvider(BaseLLMProvider):
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "openai/gpt-oss-20b",
        timeout_seconds: float = 15.0
    ):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        self.model = os.environ.get("GROQ_MODEL", model)
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
        self.timeout = timeout_seconds

        if not self.api_key:
            logger.warning("GROQ_API_KEY not found in environment. GroqProvider calls will fail unless configured.")

    def generate_completion(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[ToolDefinition]] = None,
        temperature: float = 0.1
    ) -> LLMResponse:
        if not self.api_key:
            raise ValueError("GROQ_API_KEY is missing. Configure environment variable before calling Groq API.")

        formatted_messages = []
        for msg in messages:
            m_dict = {"role": msg.role}
            if msg.content is not None:
                m_dict["content"] = msg.content
            if msg.tool_calls:
                formatted_tc = []
                for tc in msg.tool_calls:
                    fn = tc.get("function", {})
                    args_val = fn.get("arguments", {})
                    if isinstance(args_val, dict):
                        args_str = json.dumps(args_val)
                    else:
                        args_str = str(args_val)

                    formatted_tc.append({
                        "id": tc.get("id", "call_0"),
                        "type": "function",
                        "function": {
                            "name": fn.get("name"),
                            "arguments": args_str
                        }
                    })
                m_dict["tool_calls"] = formatted_tc
            if msg.tool_call_id:
                m_dict["tool_call_id"] = msg.tool_call_id
            if msg.name:
                m_dict["name"] = msg.name
            formatted_messages.append(m_dict)

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": formatted_messages,
            "temperature": temperature
        }

        if tools:
            formatted_tools = []
            for t in tools:
                formatted_tools.append({
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters
                    }
                })
            payload["tools"] = formatted_tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(self.base_url, headers=headers, json=payload)
                if response.status_code != 200:
                    logger.error(f"Groq API returned error status {response.status_code}: {response.text}")
                    raise RuntimeError(f"Groq API Error ({response.status_code}): {response.text}")

                res_data = response.json()
                choice = res_data["choices"][0]
                message_out = choice["message"]
                finish_reason = choice.get("finish_reason", "stop")

                tool_calls_parsed = []
                if "tool_calls" in message_out and message_out["tool_calls"]:
                    for tc in message_out["tool_calls"]:
                        fn = tc.get("function", {})
                        args_str = fn.get("arguments", "{}")
                        try:
                            parsed_args = json.loads(args_str) if isinstance(args_str, str) else args_str
                        except Exception:
                            parsed_args = {}

                        tool_calls_parsed.append({
                            "id": tc.get("id"),
                            "type": "function",
                            "function": {
                                "name": fn.get("name"),
                                "arguments": parsed_args
                            }
                        })

                return LLMResponse(
                    content=message_out.get("content"),
                    tool_calls=tool_calls_parsed,
                    finish_reason=finish_reason
                )

        except Exception as e:
            logger.error(f"Failed to generate completion from Groq API: {str(e)}")
            raise
