import { useEffect, useRef, useState } from 'react'
import type { GameState } from '../types'
import MessageBubble from './MessageBubble'
import QuestionInput from './QuestionInput'
import { toggleFavorite, isFavorite } from './PuzzleBrowser'

interface Props {
  game: GameState
  streaming: boolean
  onAsk: (question: string) => void
  onHint: () => void
  onGiveUp: () => void
}

export default function GameChat({ game, streaming, onAsk, onHint, onGiveUp }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)
  const [faved, setFaved] = useState(() => isFavorite(game.puzzle_id))

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [game.chat_history])

  useEffect(() => {
    setFaved(isFavorite(game.puzzle_id))
  }, [game.puzzle_id])

  const isPlaying = game.status === 'playing'
  const statusText = isPlaying ? '进行中' : game.status === 'solved' ? '已破解' : '已放弃'
  const remaining = game.max_questions - game.question_count

  return (
    <div className="game-box">
      <div className="game-top">
        <span className="game-status">{statusText}</span>
        <span className="game-count">剩余 <strong>{remaining}</strong> / {game.max_questions} 次</span>
        <button
          className={`btn-fav ${faved ? 'active' : ''}`}
          onClick={() => {
            toggleFavorite(game.puzzle_id)
            setFaved(!faved)
          }}
          title={faved ? '取消收藏' : '收藏此题'}
        >
          {faved ? '★' : '☆'}
        </button>
        <div className="game-actions">
          <button className="btn-hint" onClick={onHint} disabled={!isPlaying}>提示</button>
          <button className="btn-giveup" onClick={onGiveUp} disabled={!isPlaying}>放弃</button>
        </div>
      </div>

      <div className="soup-face-card">
        <div className="soup-face-label">汤面</div>
        <p>{game.soup_face}</p>
      </div>

      <div className="chat-body">
        {game.chat_history.map((msg, i) => (
          <MessageBubble key={i} message={msg} />
        ))}

        {streaming && (
          <div className="msg-row host">
            <div className="msg-avatar">🎩</div>
            <div className="msg-bubble thinking">...</div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <QuestionInput
        onSubmit={onAsk}
        disabled={!isPlaying || streaming}
        remaining={remaining}
      />
    </div>
  )
}
