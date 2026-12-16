from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.core.config import FRONTEND_ORIGINS, OLLAMA_MODEL
from backend.routes.chat import router as chat_router
from backend.schemas.chat_schema import HealthResponse

app = FastAPI(title="Local AI Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.get("/", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok", model=OLLAMA_MODEL)
