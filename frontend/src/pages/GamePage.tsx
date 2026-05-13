import GameChat from '../components/GameChat'
import ResultModal from '../components/ResultModal'
import type { GameState } from '../types'

interface Props {
  game: GameState
  streaming: boolean
  error: string | null
  result: { soup_bottom: string; solved: boolean } | null
  onAsk: (question: string) => void
  onHint: () => void
  onGiveUp: () => void
  onRestart: () => void
}

export default function GamePage({ game, streaming, error, result, onAsk, onHint, onGiveUp, onRestart }: Props) {
  return (
    <div className="page game-page">
      {error && <div className="error-banner">{error}</div>}
      <GameChat
        game={game}
        streaming={streaming}
        onAsk={onAsk}
        onHint={onHint}
        onGiveUp={onGiveUp}
      />
      {result && (
        <ResultModal
          soupBottom={result.soup_bottom}
          solved={result.solved}
          onRestart={onRestart}
        />
      )}
    </div>
  )
}
