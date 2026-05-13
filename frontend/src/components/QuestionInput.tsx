import { useState, useRef, useEffect } from 'react'

interface Props {
  onSubmit: (question: string) => void
  disabled: boolean
  remaining: number
}

export default function QuestionInput({ onSubmit, disabled, remaining }: Props) {
  const [input, setInput] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!disabled && inputRef.current) {
      inputRef.current.focus()
    }
  }, [disabled])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const q = input.trim()
    if (!q || disabled || remaining <= 0) return
    onSubmit(q)
    setInput('')
  }

  return (
    <form className="q-input" onSubmit={handleSubmit}>
      <input
        ref={inputRef}
        type="text"
        value={input}
        onChange={e => setInput(e.target.value)}
        placeholder={disabled ? '主持人思考中...' : remaining <= 0 ? '已达提问上限' : '输入你的推理或提问...'}
        disabled={disabled || remaining <= 0}
        maxLength={200}
      />
      <button type="submit" disabled={disabled || !input.trim() || remaining <= 0}>
        发送
      </button>
    </form>
  )
}
