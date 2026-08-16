from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class Route(str, Enum):
    rag = "RAG"
    action = "ACTION"


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)
    employee_id: str | None = Field(default=None, max_length=64)
    conversation_id: str = Field(default_factory=lambda: str(uuid4()))


class Citation(BaseModel):
    article_id: str
    title: str
    snippet: str
    score: float


class ReasoningStep(BaseModel):
    agent: str
    status: str
    latency_ms: int
    summary: str
    details: dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    conversation_id: str
    route: Route
    answer: str
    confidence: float
    citations: list[Citation] = Field(default_factory=list)
    reasoning: list[ReasoningStep] = Field(default_factory=list)
    critic_score: int
    retry_recommended: bool = False
