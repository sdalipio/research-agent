# Autonomous Research Agent

An **agentic AI** that answers questions by planning its own multi-step approach —
autonomously deciding which tools to call, chaining them, self-correcting when a
tool fails, and returning a synthesized, source-cited answer with a visible
reasoning trace.

Unlike a RAG chatbot (which answers from one document), this agent **decides for
itself** what to do: search the web, do exact math, or both — in whatever order
the question requires.

Built with **LangGraph** for the agent loop and **Groq** (free tier) for the LLM.

## What makes it an "agent" (not just a chatbot)

- 🧠 **Plans its own steps** — reasons about what it needs, then acts
- 🔧 **Uses tools** — web search + calculator, chosen dynamically via tool-calling
- 🔁 **Loops** — observe → decide → act, until it has enough to answer
- 🛟 **Self-corrects** — if a tool errors/returns junk, it retries a different way
- 🛑 **Guardrails** — hard cap on steps so it can never loop forever
- 📄 **Cites sources** — every fact links back to where it came from
- 👁️ **Visible reasoning** — streams each thinking/tool step live

## Architecture

```
              ┌──────────────────────────────────────┐
   question → │  plan  ──► need a tool? ──► tools ──┐  │
              │    ▲                                │  │
              │    └────────────loop────────────────┘  │
              │    │                                    │
              │    └─ ready ──► synthesize ──► answer   │
              └──────────────────────────────────────┘
                     (LangGraph state machine)
```

- **plan node** — LLM decides: call a tool, or we're ready to answer
- **tool node** — runs the chosen tool (web_search / calculator), feeds result back
- **synthesize node** — writes the final cited answer
- Conditional edge loops plan↔tools until done or `MAX_STEPS` reached

## Tech stack (100% free, no credit card)

| Layer | Tool |
|---|---|
| Agent framework | LangGraph |
| LLM | Groq free tier (`llama-3.1-8b-instant`) |
| Web search | DuckDuckGo (`ddgs`, no key) |
| Calculator | Safe `ast`-based math (no `eval`) |
| API | FastAPI (SSE streaming) |
| Language | Python 3.11+ |

## Setup

The project is split into two sibling apps:

```
ResearchAgent/
├── research-agent-api/       # Python backend (agent + FastAPI)
└── research-agent-frontend/  # React "Mission Control" UI
```

### Backend — `research-agent-api/`
```bash
cd research-agent-api
pip install -r requirements.txt
cp .env.example .env        # add your FREE Groq key from console.groq.com/keys
```

**Terminal (interactive):**
```bash
python cli.py
# or one-shot:
python cli.py "Find the population of the Philippines, then project it 10 years at 1.5% growth"
```

**As an API (powers the web UI):**
```bash
uvicorn api.main:app --port 8000 --reload
# POST /ask  {"question": "..."}  -> streams reasoning steps + answer (SSE)
# GET  /health
```

### Frontend — `research-agent-frontend/`
```bash
cd research-agent-frontend
npm install
npm run dev        # opens http://localhost:5173
```
Make sure the API is running on port 8000 first (or set `VITE_API_URL` in
`research-agent-frontend/.env`). The UI shows each reasoning step animate into a
live timeline, ending with the highlighted, source-cited answer.

## Example

> **Q:** "Find the current population of the Philippines, then calculate what it
> would be after 10 years growing at 1.5% per year."
>
> 🔧 `web_search("current population of the Philippines")` → ~112.7M
> 🔧 `calculator("112729484 * 1.015**10")` → 130,827,168
> ✅ "The Philippines' population (~112.7M) would reach ~130.8M after 10 years at
> 1.5% annual growth." *(with source URLs)*

## Roadmap

- [x] Agent core (LangGraph plan→tool→synthesize loop)
- [x] Web search + calculator tools
- [x] Self-correction + max-steps guardrail
- [x] CLI with live reasoning trace
- [x] FastAPI streaming endpoint
- [x] **React UI** — "Mission Control" live reasoning timeline + streaming answers
- [ ] Additional tools (document reader, memory/database)
- [ ] Deploy (backend on Render, frontend on Vercel)
