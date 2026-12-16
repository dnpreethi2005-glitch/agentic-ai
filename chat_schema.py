from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    status: str
    model: str


class ModelsResponse(BaseModel):
    models: list[str]
    selected_model: str
    cloud_model: str
    cloud_configured: bool


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: UUID | None = None
    model: str | None = Field(default=None, max_length=200)
    provider: Literal["ollama", "openrouter"] = "ollama"

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message cannot be empty.")
        return cleaned

    @field_validator("model")
    @classmethod
    def model_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Model cannot be empty.")
        return cleaned


class ChatResponse(BaseModel):
    session_id: UUID
    model: str
    provider: Literal["ollama", "openrouter"]
    response: str


class ClearRequest(BaseModel):
    session_id: UUID


class ClearResponse(BaseModel):
    session_id: UUID
    cleared: bool
