import { useState, useCallback, useRef } from 'react'
import type { GameState, ChatMessage } from '../types'
import * as api from '../api/client'
import { markPlayed } from '../components/PuzzleBrowser'

export function useGame() {
  const [game, setGame] = useState<GameState | null>(null)
  const [loading, setLoading] = useState(false)
  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<{ soup_bottom: string; solved: boolean } | null>(null)
  const gameRef = useRef<GameState | null>(null)

  const startGame = useCallback(async (difficulty?: number, category?: string, puzzleId?: number, online?: boolean) => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const g = await api.createGame(difficulty, category, puzzleId, online)
      gameRef.current = g
      setGame(g)
    } catch (e) {
      setError(e instanceof Error ? e.message : '未知错误')
    } finally {
      setLoading(false)
    }
  }, [])

  const ask = useCallback(async (question: string) => {
    const currentGame = gameRef.current
    if (!currentGame || currentGame.status !== 'playing') return

    setStreaming(true)
    setError(null)

    const userMsg: ChatMessage = { role: 'user', content: question }
    const newCount = currentGame.question_count + 1

    const updatedGame: GameState = {
      ...currentGame,
      chat_history: [...currentGame.chat_history, userMsg],
      question_count: newCount,
      remaining_questions: currentGame.max_questions - newCount,
    }
    gameRef.current = updatedGame
    setGame(updatedGame)

    let fullJudgment = ''
    try {
      for await (const chunk of api.askQuestion(currentGame.id, question)) {
        if (chunk.token) {
          fullJudgment += chunk.token
        }
        if (chunk.done) {
          const judgment = chunk.judgment || fullJudgment || '不重要'
          const hintText = chunk.hint && typeof chunk.hint === 'string' && chunk.hint.trim() && chunk.hint !== 'null' ? chunk.hint : null

          // When player asks for hint, show hint text, not "提示请求"
          const assistantContent = (judgment === '提示请求' && hintText) ? hintText : judgment
          const assistantMsg: ChatMessage = { role: 'assistant', content: assistantContent }

          const qc = chunk.question_count ?? newCount
          const next: GameState = {
            ...gameRef.current!,
            chat_history: [...gameRef.current!.chat_history, assistantMsg],
            question_count: qc,
            remaining_questions: gameRef.current!.max_questions - qc,
            status: (chunk.game_status as GameState['status']) ?? gameRef.current!.status,
          }
          gameRef.current = next
          setGame(next)

          if (hintText && judgment !== '提示请求') {
            const hintMsg: ChatMessage = { role: 'assistant', content: hintText }
            const withHint: GameState = {
              ...gameRef.current,
              chat_history: [...gameRef.current.chat_history, hintMsg],
            }
            gameRef.current = withHint
            setGame(withHint)
          }

          if (chunk.game_status === 'solved' || chunk.game_status === 'gave_up') {
            markPlayed(gameRef.current!.puzzle_id)
            setResult({
              soup_bottom: chunk.soup_bottom || '',
              solved: chunk.game_status === 'solved',
            })
          }
          break
        }
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : '提问失败')
      const rollback: GameState = {
        ...gameRef.current!,
        question_count: gameRef.current!.question_count - 1,
        remaining_questions: gameRef.current!.remaining_questions + 1,
      }
      gameRef.current = rollback
      setGame(rollback)
    } finally {
      setStreaming(false)
    }
  }, [])

  const hint = useCallback(async () => {
    const currentGame = gameRef.current
    if (!currentGame) return
    try {
      const res = await api.getHint(currentGame.id)
      const hintMsg: ChatMessage = { role: 'assistant', content: res.hint }
      const withHint: GameState = {
        ...currentGame,
        chat_history: [...currentGame.chat_history, hintMsg],
      }
      gameRef.current = withHint
      setGame(withHint)
    } catch (e) {
      setError(e instanceof Error ? e.message : '获取提示失败')
    }
  }, [])

  const surrender = useCallback(async () => {
    const currentGame = gameRef.current
    if (!currentGame) return
    try {
      const res = await api.giveUp(currentGame.id)
      const done: GameState = { ...currentGame, status: 'gave_up' as const }
      gameRef.current = done
      setGame(done)
      markPlayed(currentGame.puzzle_id)
      setResult({ soup_bottom: res.soup_bottom, solved: false })
    } catch (e) {
      setError(e instanceof Error ? e.message : '操作失败')
    }
  }, [])

  const reset = useCallback(() => {
    gameRef.current = null
    setGame(null)
    setResult(null)
    setError(null)
    setStreaming(false)
  }, [])

  return { game, loading, streaming, error, result, startGame, ask, hint, surrender, reset }
}
