import { useState } from 'react'
import { Send, Square } from 'lucide-react'

const EXAMPLES = [
  'Find the population of the Philippines, then project it 10 years at 1.5% growth',
  'What is 48273 multiplied by 8912, then divided by 7?',
  'Compare the GDP of the Philippines and Vietnam — which is larger?',
]

export default function PromptBar({ onSubmit, onStop, isRunning }) {
  const [value, setValue] = useState('')

  const submit = () => {
    const q = value.trim()
    if (!q || isRunning) return
    onSubmit(q)
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <div>
      <div className="glass prompt">
        <textarea
          rows={1}
          placeholder="Ask the agent anything…  (it will search, calculate, and reason)"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKeyDown}
          disabled={isRunning}
        />
        {isRunning ? (
          <button className="btn btn-stop" onClick={onStop}>
            <Square size={15} /> Stop
          </button>
        ) : (
          <button className="btn btn-primary" onClick={submit} disabled={!value.trim()}>
            <Send size={15} /> Ask
          </button>
        )}
      </div>

      <div className="chips">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            className="chip"
            onClick={() => !isRunning && setValue(ex)}
          >
            {ex.length > 52 ? ex.slice(0, 52) + '…' : ex}
          </button>
        ))}
      </div>
    </div>
  )
}
