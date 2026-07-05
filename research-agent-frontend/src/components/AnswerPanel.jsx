import { motion } from 'framer-motion'
import { CheckCircle2 } from 'lucide-react'

// Renders the final answer, turning any URLs into clickable links.
function linkify(text) {
  const parts = text.split(/(https?:\/\/[^\s)]+)/g)
  return parts.map((part, i) =>
    /^https?:\/\//.test(part) ? (
      <a key={i} href={part} target="_blank" rel="noreferrer">{part}</a>
    ) : (
      <span key={i}>{part}</span>
    ),
  )
}

export default function AnswerPanel({ answer }) {
  return (
    <motion.div
      className="answer"
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <div className="label"><CheckCircle2 size={15} /> Answer</div>
      <div className="text">{linkify(answer)}</div>
    </motion.div>
  )
}
