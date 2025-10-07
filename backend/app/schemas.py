from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[Message] = Field(default_factory=list)


class SourceChunk(BaseModel):
    title: str | None = None
    content: str


class ChatResponse(BaseModel):
    answer: str
    source_chunks: list[SourceChunk]
