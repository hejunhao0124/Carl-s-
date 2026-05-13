import type { GameState, AskResponse, PuzzleListItem } from '../types'

const BASE = '/api'

export async function fetchPuzzles(category?: string, difficulty?: number): Promise<PuzzleListItem[]> {
  const params = new URLSearchParams()
  if (category) params.set('category', category)
  if (difficulty) params.set('difficulty', String(difficulty))
  const resp = await fetch(`${BASE}/puzzles?${params}`)
  if (!resp.ok) throw new Error('获取谜题列表失败')
  return resp.json()
}

export async function createGame(
  difficulty?: number,
  category?: string,
  puzzleId?: number,
  online?: boolean,
): Promise<GameState> {
  const body: Record<string, unknown> = {}
  if (difficulty) body.difficulty = difficulty
  if (category) body.category = category
  if (puzzleId) body.puzzle_id = puzzleId
  if (online) body.online = true

  const resp = await fetch(`${BASE}/games`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!resp.ok) {
    const err = await resp.json()
    throw new Error(err.detail || '创建游戏失败')
  }
  return resp.json()
}

export async function getGame(gameId: number): Promise<GameState> {
  const resp = await fetch(`${BASE}/games/${gameId}`)
  if (!resp.ok) throw new Error('获取游戏失败')
  return resp.json()
}

export async function* askQuestion(gameId: number, question: string): AsyncGenerator<AskResponse> {
  const resp = await fetch(`${BASE}/games/${gameId}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  if (!resp.ok) {
    const err = await resp.json()
    throw new Error(err.detail || '提问失败')
  }

  const reader = resp.body?.getReader()
  if (!reader) throw new Error('无法读取响应流')

  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          yield JSON.parse(line.slice(6))
        } catch {
          // skip unparsable chunks
        }
      }
    }
  }

  if (buffer.startsWith('data: ')) {
    try {
      yield JSON.parse(buffer.slice(6))
    } catch {
      // skip
    }
  }
}

export async function getHint(gameId: number): Promise<{ hint: string }> {
  const resp = await fetch(`${BASE}/games/${gameId}/hint`, { method: 'POST' })
  if (!resp.ok) throw new Error('获取提示失败')
  return resp.json()
}

export async function giveUp(gameId: number): Promise<{ soup_bottom: string; game_status: string }> {
  const resp = await fetch(`${BASE}/games/${gameId}/giveup`, { method: 'POST' })
  if (!resp.ok) throw new Error('操作失败')
  return resp.json()
}
