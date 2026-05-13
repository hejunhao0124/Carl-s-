import { useGame } from './hooks/useGame'
import HomePage from './pages/HomePage'
import GamePage from './pages/GamePage'

export default function App() {
  const { game, loading, streaming, error, result, startGame, ask, hint, surrender, reset } = useGame()

  if (!game) {
    return <HomePage onStart={startGame} loading={loading} />
  }

  return (
    <GamePage
      game={game}
      streaming={streaming}
      error={error}
      result={result}
      onAsk={ask}
      onHint={hint}
      onGiveUp={surrender}
      onRestart={reset}
    />
  )
}
