import asyncio
from typing import NoReturn
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException
from httpx import ConnectError, TimeoutException
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAIError,
)
from ollama import ResponseError
from starlette.concurrency import run_in_threadpool

from backend.core.config import (
    OLLAMA_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
)
from backend.schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
    ClearRequest,
    ClearResponse,
    ModelsResponse,
)
from backend.services.ollama_service import generate_response, list_models
from backend.services.openrouter_service import (
    OpenRouterResponseError,
    generate_response as generate_openrouter_response,
)

router = APIRouter()

_conversations: dict[UUID, list[dict[str, str]]] = {}
_session_locks: dict[UUID, asyncio.Lock] = {}
_session_locks_guard = asyncio.Lock()


async def _get_session_lock(session_id: UUID) -> asyncio.Lock:
    async with _session_locks_guard:
        return _session_locks.setdefault(session_id, asyncio.Lock())


def _raise_ollama_error(
    error: ConnectionError | ConnectError | TimeoutException | ResponseError,
) -> NoReturn:
    if isinstance(error, (ConnectionError, ConnectError)):
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Make sure Ollama is running.",
        ) from error
    if isinstance(error, TimeoutException):
        raise HTTPException(
            status_code=504,
            detail="Ollama timed out. Please try again.",
        ) from error
    if error.status_code == 404:
        raise HTTPException(status_code=404, detail=error.error) from error
    raise HTTPException(
        status_code=502,
        detail=f"Ollama returned an error: {error.error}",
    ) from error


def _raise_openrouter_error(
    error: OpenAIError | OpenRouterResponseError,
) -> NoReturn:
    if isinstance(error, AuthenticationError):
        raise HTTPException(
            status_code=401,
            detail="OpenRouter rejected the API key. Check backend/.env.",
        ) from error
    if isinstance(error, APITimeoutError):
        raise HTTPException(
            status_code=504,
            detail="OpenRouter timed out. Please try again.",
        ) from error
    if isinstance(error, APIConnectionError):
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to OpenRouter. Check your internet connection.",
        ) from error
    if isinstance(error, APIStatusError):
        status_code = 404 if error.status_code == 404 else 502
        if error.status_code == 429:
            status_code = 429
        raise HTTPException(
            status_code=status_code,
            detail=f"OpenRouter returned HTTP {error.status_code}.",
        ) from error
    raise HTTPException(status_code=502, detail=str(error)) from error


@router.get("/models", response_model=ModelsResponse)
async def get_models() -> ModelsResponse:
    try:
        models = await run_in_threadpool(list_models)
    except (
        ConnectionError,
        ConnectError,
        TimeoutException,
        ResponseError,
    ) as error:
        _raise_ollama_error(error)
    return ModelsResponse(
        models=models,
        selected_model=OLLAMA_MODEL,
        cloud_model=OPENROUTER_MODEL,
        cloud_configured=bool(OPENROUTER_API_KEY),
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session_id = request.session_id or uuid4()
    selected_model = request.model or (
        OLLAMA_MODEL if request.provider == "ollama" else OPENROUTER_MODEL
    )
    lock = await _get_session_lock(session_id)

    async with lock:
        history = _conversations.setdefault(session_id, [])
        history.append({"role": "user", "content": request.message})

        try:
            if request.provider == "ollama":
                available_models = await run_in_threadpool(list_models)
                if selected_model not in available_models:
                    raise HTTPException(
                        status_code=404,
                        detail=(
                            f"Model '{selected_model}' is not installed in Ollama. "
                            f"Install it with: ollama pull {selected_model}"
                        ),
                    )
                response_text = await run_in_threadpool(
                    generate_response,
                    selected_model,
                    history.copy(),
                )
            else:
                if not OPENROUTER_API_KEY:
                    raise HTTPException(
                        status_code=503,
                        detail=(
                            "OpenRouter is not configured. Add "
                            "OPENROUTER_API_KEY to backend/.env."
                        ),
                    )
                response_text = await run_in_threadpool(
                    generate_openrouter_response,
                    selected_model,
                    history.copy(),
                )
        except HTTPException:
            history.pop()
            raise
        except (
            ConnectionError,
            ConnectError,
            TimeoutException,
            ResponseError,
        ) as error:
            history.pop()
            _raise_ollama_error(error)
        except (OpenAIError, OpenRouterResponseError) as error:
            history.pop()
            _raise_openrouter_error(error)

        history.append({"role": "assistant", "content": response_text})
        return ChatResponse(
            session_id=session_id,
            model=selected_model,
            provider=request.provider,
            response=response_text,
        )


@router.post("/clear", response_model=ClearResponse)
async def clear_conversation(request: ClearRequest) -> ClearResponse:
    lock = await _get_session_lock(request.session_id)
    async with lock:
        cleared = _conversations.pop(request.session_id, None) is not None
    return ClearResponse(session_id=request.session_id, cleared=cleared)
