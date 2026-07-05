"""FastAPI service exposing the Research Agent.

This is the seam the future React UI connects to — no rework needed later.

    POST /ask     -> streams reasoning steps + final answer as SSE
    GET  /health  -> liveness check

Run:  uvicorn api.main:app --reload
"""

import json
import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.config import has_api_key
from src.agent.graph import agent_graph, initial_state

app = FastAPI(title="Research Agent API", version="1.0.0")

# Allow a future React frontend (Vite dev + deployed) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to the real frontend origin in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok", "groq_configured": has_api_key()}


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _event_stream(question: str):
    """Stream reasoning steps to the client AS THEY HAPPEN.

    LangGraph's `.stream()` is a synchronous generator, so we run it in a worker
    thread and hand each new step to the async endpoint through an asyncio.Queue.
    This makes the UI show the agent "thinking" live, rather than all at once.
    """
    if not has_api_key():
        yield _sse("error", {"message": "GROQ_API_KEY not configured on the server."})
        return

    seen = 0
    final = ""
    try:
        # Native async streaming: LangGraph runs the sync nodes in a threadpool
        # and yields each super-step's state to the event loop, so steps reach
        # the client the moment they're produced (genuinely live).
        async for chunk in agent_graph.astream(
            initial_state(question), stream_mode="values"
        ):
            trace = chunk.get("trace", [])
            for step in trace[seen:]:
                yield _sse("step", step)
                await asyncio.sleep(0)  # hint the loop to flush this frame
            seen = len(trace)
            final = chunk.get("answer", final)
        yield _sse("done", {"answer": final})
    except Exception as e:  # surface errors to the client instead of hanging
        yield _sse("error", {"message": str(e)})


@app.post("/ask")
async def ask(req: AskRequest):
    return StreamingResponse(
        _event_stream(req.question),
        media_type="text/event-stream",
    )
