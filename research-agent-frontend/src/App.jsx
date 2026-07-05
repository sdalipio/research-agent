import { useEffect, useRef, useState } from 'react'
import { AnimatePresence } from 'framer-motion'
import { Sparkles } from 'lucide-react'

import AuroraBackground from './components/AuroraBackground'
import PromptBar from './components/PromptBar'
import StepCard from './components/StepCard'
import AnswerPanel from './components/AnswerPanel'
import { streamAsk, checkHealth } from './services/agentApi'

const STEP_TYPES = ['think', 'tool_call', 'tool_result']
const REVEAL_MS = 550 // min delay between revealing steps, so it always animates

export default function App() {
  const [steps, setSteps] = useState([])
  const [answer, setAnswer] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const [error, setError] = useState('')
  const [health, setHealth] = useState({ status: '...', groq_configured: true })

  const abortRef = useRef(null)
  // Reveal queue: frames arrive (possibly in a burst) → we drip them out.
  const pendingRef = useRef([])
  const finalRef = useRef(null)
  const timerRef = useRef(null)

  useEffect(() => {
    checkHealth().then(setHealth)
    return () => clearInterval(timerRef.current)
  }, [])

  const startReveal = () => {
    clearInterval(timerRef.current)
    timerRef.current = setInterval(() => {
      if (pendingRef.current.length > 0) {
        const next = pendingRef.current.shift()
        setSteps((s) => [...s, next])
      } else if (finalRef.current !== null) {
        // All steps shown → reveal the answer and stop.
        setAnswer(finalRef.current)
        finalRef.current = null
        setIsRunning(false)
        clearInterval(timerRef.current)
      }
    }, REVEAL_MS)
  }

  const handleSubmit = async (question) => {
    setSteps([])
    setAnswer('')
    setError('')
    setIsRunning(true)
    pendingRef.current = []
    finalRef.current = null
    startReveal()

    const controller = new AbortController()
    abortRef.current = controller

    try {
      await streamAsk(
        question,
        (frame) => {
          if (frame.type && STEP_TYPES.includes(frame.type)) {
            pendingRef.current.push(frame)
          } else if (frame.type === 'answer') {
            finalRef.current = frame.content
          } else if ('answer' in frame) {
            finalRef.current = frame.answer
          } else if (frame.message) {
            setError(frame.message)
          }
        },
        controller.signal,
      )
    } catch (e) {
      if (e.name !== 'AbortError') {
        setError('Could not reach the agent. Is the backend running on ' +
          (import.meta.env.VITE_API_URL || 'http://localhost:8000') + '?')
        setIsRunning(false)
        clearInterval(timerRef.current)
      }
    }
  }

  const handleStop = () => {
    abortRef.current?.abort()
    clearInterval(timerRef.current)
    pendingRef.current = []
    finalRef.current = null
    setIsRunning(false)
  }

  const online = health.status === 'ok'
  const showEmpty = !isRunning && steps.length === 0 && !answer && !error

  return (
    <>
      <AuroraBackground />
      <div className="shell">
        <header className="header">
          <div className="badge">
            <span className={'dot' + (online ? '' : ' down')} />
            {online ? 'Agent online' : 'Backend offline'}
          </div>
          <h1>Research Agent</h1>
          <p>Watch an autonomous agent search, calculate, and reason — step by step.</p>
        </header>

        <PromptBar onSubmit={handleSubmit} onStop={handleStop} isRunning={isRunning} />

        {error && <div className="error-box">{error}</div>}

        {showEmpty && (
          <div className="empty">
            <Sparkles size={18} style={{ verticalAlign: '-3px', marginRight: 6 }} />
            Ask a question or tap an example to see the agent think.
          </div>
        )}

        <div className="timeline">
          <AnimatePresence>
            {steps.map((step, i) => (
              <StepCard key={i} step={step} />
            ))}
          </AnimatePresence>
        </div>

        {isRunning && (
          <div className="thinking">
            <span className="pulse"><i /><i /><i /></span>
            Agent is working…
          </div>
        )}

        {answer && <AnswerPanel answer={answer} />}
      </div>
    </>
  )
}
