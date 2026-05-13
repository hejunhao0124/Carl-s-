import { useState, useEffect } from 'react'
import type { PuzzleListItem } from '../types'
import { CATEGORIES, DIFFICULTY_LABELS } from '../types'
import { fetchPuzzles } from '../api/client'

const PLAYED_KEY = 'turtle_soup_played'
const FAV_KEY = 'turtle_soup_favorites'

function getPlayedIds(): Set<number> {
  try {
    const raw = localStorage.getItem(PLAYED_KEY)
    return new Set(raw ? JSON.parse(raw) : [])
  } catch { return new Set() }
}

function getFavoriteIds(): Set<number> {
  try {
    const raw = localStorage.getItem(FAV_KEY)
    return new Set(raw ? JSON.parse(raw) : [])
  } catch { return new Set() }
}

export function toggleFavorite(puzzleId: number): boolean {
  try {
    const ids = getFavoriteIds()
    if (ids.has(puzzleId)) {
      ids.delete(puzzleId)
    } else {
      ids.add(puzzleId)
    }
    localStorage.setItem(FAV_KEY, JSON.stringify([...ids]))
    return ids.has(puzzleId)
  } catch { return false }
}

export function isFavorite(puzzleId: number): boolean {
  return getFavoriteIds().has(puzzleId)
}

interface Props {
  onSelect: (puzzleId: number) => void
  loading: boolean
}

export default function PuzzleBrowser({ onSelect, loading }: Props) {
  const [puzzles, setPuzzles] = useState<PuzzleListItem[]>([])
  const [filterCategory, setFilterCategory] = useState('')
  const [filterDifficulty, setFilterDifficulty] = useState(0)
  const [showFavorites, setShowFavorites] = useState(false)
  const [fetching, setFetching] = useState(true)
  const [playedIds] = useState<Set<number>>(getPlayedIds)
  const [favIds, setFavIds] = useState<Set<number>>(getFavoriteIds)

  useEffect(() => {
    let cancelled = false
    setFetching(true)
    fetchPuzzles(filterCategory || undefined, filterDifficulty || undefined)
      .then(data => {
        if (!cancelled) setPuzzles(data)
      })
      .catch(() => {})
      .finally(() => {
        if (!cancelled) setFetching(false)
      })
    return () => { cancelled = true }
  }, [filterCategory, filterDifficulty])

  const difficultyDots = (d: number) => {
    const filled = Math.round(d)
    return (
      <span className="diff-dots">
        {[1, 2, 3, 4, 5].map(i => (
          <span key={i} className={`dot ${i <= filled ? 'filled' : ''}`} />
        ))}
      </span>
    )
  }

  return (
    <div className="puzzle-browser">
      <div className="browser-filters">
        <div className="filter-row">
          {['', ...CATEGORIES].map(c => (
            <button
              key={c}
              className={`filter-chip ${filterCategory === c ? 'active' : ''}`}
              onClick={() => setFilterCategory(c)}
            >
              {c || '全部'}
            </button>
          ))}
        </div>
        <div className="filter-row">
          {[0, 1, 2, 3, 4, 5].map(d => (
            <button
              key={d}
              className={`filter-chip ${filterDifficulty === d ? 'active' : ''}`}
              onClick={() => setFilterDifficulty(d)}
            >
              {d === 0 ? '全部难度' : DIFFICULTY_LABELS[d]}
            </button>
          ))}
          <button
            className={`filter-chip fav-filter ${showFavorites ? 'active' : ''}`}
            onClick={() => setShowFavorites(!showFavorites)}
          >
            {'★'} 收藏
          </button>
        </div>
      </div>

      {fetching ? (
        <div className="browser-loading">加载中...</div>
      ) : (() => {
        const filtered = showFavorites ? puzzles.filter(p => favIds.has(p.id)) : puzzles
        if (filtered.length === 0) {
          return <div className="browser-empty">{showFavorites ? '还没有收藏的谜题' : '没有匹配的谜题'}</div>
        }
        return (
          <div className="puzzle-list">
            {filtered.map(p => (
              <div key={p.id} className="puzzle-card-row">
                <button
                  className="puzzle-card"
                  onClick={() => onSelect(p.id)}
                  disabled={loading}
                >
                  <div className="puzzle-card-header">
                    <span className="puzzle-category">{p.category}</span>
                    <div style={{display:'flex', alignItems:'center', gap:8}}>
                      {playedIds.has(p.id) && <span className="played-badge">已玩过</span>}
                      {difficultyDots(p.difficulty)}
                    </div>
                  </div>
                  <p className="puzzle-card-face">{p.soup_face}</p>
                </button>
                <button
                  className={`fav-star ${favIds.has(p.id) ? 'active' : ''}`}
                  onClick={(e) => {
                    e.stopPropagation()
                    toggleFavorite(p.id)
                    setFavIds(getFavoriteIds())
                  }}
                  title={favIds.has(p.id) ? '取消收藏' : '收藏'}
                >
                  {favIds.has(p.id) ? '★' : '☆'}
                </button>
              </div>
            ))}
          </div>
        )
      })()}

      {loading && <div className="browser-loading">正在准备谜题...</div>}
    </div>
  )
}

export function markPlayed(puzzleId: number) {
  try {
    const ids = getPlayedIds()
    ids.add(puzzleId)
    localStorage.setItem(PLAYED_KEY, JSON.stringify([...ids]))
  } catch { /* localStorage not available */ }
}
