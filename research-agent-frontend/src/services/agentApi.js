// Talks to the Research Agent FastAPI backend.
// Reuses the fetch + ReadableStream SSE-parsing pattern from StudyGuide.

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Streams the agent's reasoning. `onEvent` receives parsed frames:
//   { type: 'think' | 'tool_call' | 'tool_result' | 'answer', content }
//   { answer }                      (final "done" frame)
//   { message }                     (error frame)
export async function streamAsk(question, onEvent, signal) {
  const res = await fetch(`${API_URL}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
    signal,
  })
  if (!res.ok || !res.body) {
    throw new Error(`Agent request failed (${res.status})`)
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const parts = buffer.split('\n\n')
    buffer = parts.pop() || ''
    for (const part of parts) {
      // Each SSE frame is "event: <name>\ndata: <json>"
      const dataLine = part
        .split('\n')
        .find((l) => l.startsWith('data:'))
      if (!dataLine) continue
      try {
        onEvent(JSON.parse(dataLine.slice(5).trim()))
      } catch {
        /* ignore malformed frame */
      }
    }
  }
}

export async function checkHealth() {
  try {
    const res = await fetch(`${API_URL}/health`)
    return await res.json()
  } catch {
    return { status: 'down', groq_configured: false }
  }
}
