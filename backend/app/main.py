from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import ChatRequest, ChatResponse
from app.orchestrator import Orchestrator
from app.tracing.setup import configure_tracing

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
configure_tracing(app)

orchestrator = Orchestrator()


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "service": settings.app_name, "demo_mode": settings.demo_mode}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    return orchestrator.handle(request)
