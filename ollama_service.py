from ollama import Client

from backend.core.config import (
    OLLAMA_HOST,
    OLLAMA_TIMEOUT_SECONDS,
)

client = Client(host=OLLAMA_HOST, timeout=OLLAMA_TIMEOUT_SECONDS)


def list_models() -> list[str]:
    response = client.list()
    return [model.model for model in response.models]


def generate_response(
    model: str,
    messages: list[dict[str, str]],
) -> str:
    response = client.chat(model=model, messages=messages)
    return response.message.content
