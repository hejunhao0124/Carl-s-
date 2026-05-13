export interface Puzzle {
  id: number
  soup_face: string
  difficulty: number
  category: string
  source: string
}

export interface PuzzleListItem {
  id: number
  soup_face: string
  difficulty: number
  category: string
}

export interface GameState {
  id: number
  puzzle_id: number
  soup_face: string
  status: 'playing' | 'solved' | 'gave_up'
  chat_history: ChatMessage[]
  question_count: number
  max_questions: number
  remaining_questions: number
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system'
  content: string
}

export interface AskResponse {
  judgment?: string
  hint?: string | null
  soup_bottom?: string | null
  game_status?: string
  question_count?: number
  remaining_questions?: number
  error?: string
  token?: string
  done?: boolean
}

export const CATEGORIES = ['悬疑', '恐怖', '推理', '情感', '搞笑'] as const

export const DIFFICULTY_LABELS: Record<number, string> = {
  1: '入门',
  2: '简单',
  3: '中等',
  4: '困难',
  5: '地狱',
}
