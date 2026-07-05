import { motion } from 'framer-motion'
import { Brain, Wrench, FileText } from 'lucide-react'

const META = {
  think:       { label: 'Thinking',    Icon: Brain },
  tool_call:   { label: 'Tool Call',   Icon: Wrench },
  tool_result: { label: 'Result',      Icon: FileText },
}

export default function StepCard({ step }) {
  const meta = META[step.type] || META.think
  const { Icon } = meta

  // Truncate long tool results so the timeline stays readable.
  let content = step.content || ''
  const isResult = step.type === 'tool_result'
  if (isResult && content.length > 320) content = content.slice(0, 320) + ' …'

  return (
    <motion.div
      className={`step ${step.type}`}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: 'easeOut' }}
    >
      <div className="icon"><Icon size={16} /></div>
      <div className="body">
        <div className="label">{meta.label}</div>
        <div
          className={
            'content' +
            (step.type === 'tool_call' ? ' mono' : '') +
            (isResult ? ' result' : '')
          }
        >
          {content}
        </div>
      </div>
    </motion.div>
  )
}
