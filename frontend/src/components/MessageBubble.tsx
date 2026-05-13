import type { ChatMessage } from '../types'

interface Props {
  message: ChatMessage
}

export default function MessageBubble({ message }: Props) {
  if (message.role === 'system') {
    return (
      <div className="msg-system">
        <span>{message.content}</span>
      </div>
    )
  }

  const isUser = message.role === 'user'

  return (
    <div className={`msg-row ${isUser ? 'user' : 'host'}`}>
      <div className="msg-avatar">{isUser ? '你' : '🎩'}</div>
      <div className="msg-bubble">{message.content}</div>
    </div>
  )
}
