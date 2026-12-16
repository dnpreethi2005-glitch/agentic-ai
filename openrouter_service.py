from openai import OpenAI

from backend.core.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_APP_NAME,
    OPENROUTER_MODEL,
    OPENROUTER_SITE_URL,
    OLLAMA_TIMEOUT_SECONDS,
)


class OpenRouterResponseError(RuntimeError):
    """Raised when OpenRouter returns no usable assistant message."""


def generate_response(
    model: str,
    messages: list[dict[str, str]],
) -> str:
    if not OPENROUTER_API_KEY:
        raise RuntimeError(
            "OpenRouter is not configured. Add OPENROUTER_API_KEY to backend/.env."
        )

    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        timeout=OLLAMA_TIMEOUT_SECONDS,
    )
    completion = client.chat.completions.create(
        model=model or OPENROUTER_MODEL,
        messages=messages,
        extra_headers={
            "HTTP-Referer": OPENROUTER_SITE_URL,
            "X-Title": OPENROUTER_APP_NAME,
        },
    )
    content = completion.choices[0].message.content
    if not content:
        raise OpenRouterResponseError("OpenRouter returned an empty response.")
    return content
