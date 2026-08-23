"""
Abstract Base LLM Provider Definition.
Decouples agent reasoning loop from specific LLM vendors (Groq, OpenAI, Gemini, Mock).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class LLMMessage(BaseModel):
    role: str # "system", "user", "assistant", "tool"
    content: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None
    name: Optional[str] = None


class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: Dict[str, Any]


class LLMResponse(BaseModel):
    content: Optional[str] = None
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    finish_reason: str = "stop" # "stop", "tool_calls"


class BaseLLMProvider(ABC):
    @abstractmethod
    def generate_completion(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[ToolDefinition]] = None,
        temperature: float = 0.1
    ) -> LLMResponse:
        """Generates LLM response given conversation context and tool schemas."""
        pass
