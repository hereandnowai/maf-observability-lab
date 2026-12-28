"""The web API the React chat app calls. No tracing setup lives here, that is the launchers' job."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import ask

app = FastAPI(title="MAF Observability Lab")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],  # the Vite dev server, moved off 5173 because Opik uses it
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    """What the browser sends to /chat."""

    session_id: str  # one id per browser tab, so each tab keeps its own history
    message: str


class ChatReply(BaseModel):
    """What /chat sends back."""

    reply: str


@app.get("/health")
async def health() -> dict[str, str]:
    """Quick check that the server is up. Open http://localhost:8010/health in a browser."""
    return {"status": "ok"}


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatReply:
    """Pass one message to the agent and return its answer."""
    try:
        return ChatReply(reply=await ask(request.session_id, request.message))
    except Exception as error:  # a failed model call should show up as an error, not kill the server
        print(f"[chat] failed: {error}")  # so the reason appears in your terminal, not only in the browser
        raise HTTPException(status_code=500, detail=f"Agent failed: {error}") from error
