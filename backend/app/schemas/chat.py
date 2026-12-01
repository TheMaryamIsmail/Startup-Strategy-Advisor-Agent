"""Pydantic schemas for session history and follow-up advisor chat."""

from typing import Literal
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    id: int
    session_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    session_id: str
    user_message: ChatMessage
    assistant_message: ChatMessage


class SessionSummary(BaseModel):
    session_id: str
    startup_name: str
    idea_preview: str
    status: str
    feasibility_score: int | None = None
    created_at: str
    updated_at: str
