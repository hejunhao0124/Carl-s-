import { useState } from 'react'
import { CATEGORIES, DIFFICULTY_LABELS } from '../types'
import PuzzleBrowser from './PuzzleBrowser'

interface Props {
  onStart: (difficulty?: number, category?: string, puzzleId?: number, online?: boolean) => void
  loading: boolean
}

type Tab = 'random' | 'browse'

export default function SetupForm({ onStart, loading }: Props) {
  const [tab, setTab] = useState<Tab>('random')
  const [difficulty, setDifficulty] = useState(3)
  const [category, setCategory] = useState('')
  const [online, setOnline] = useState(false)

  return (
    <div className="home-content">
      <div className="hero">
        <h1 className="logo">海龟汤</h1>
        <p className="tagline">情境推理游戏 · 揭开谜底找出真相</p>
      </div>

      <div className="setup-card">
        <div className="tab-bar">
          <button className={`tab ${tab === 'random' ? 'active' : ''}`} onClick={() => setTab('random')}>
            随机匹配
          </button>
          <button className={`tab ${tab === 'browse' ? 'active' : ''}`} onClick={() => setTab('browse')}>
            浏览题库
          </button>
        </div>

        {tab === 'random' ? (
          <div className="tab-content">
            <div className="field">
              <label>难度</label>
              <div className="slider-row">
                <input
                  type="range"
                  min="1"
                  max="5"
                  value={difficulty}
                  onChange={e => setDifficulty(Number(e.target.value))}
                />
                <span className="slider-val">{DIFFICULTY_LABELS[difficulty]}</span>
              </div>
            </div>

            <div className="field">
              <label>类型</label>
              <div className="chip-row">
                <button className={`chip ${category === '' ? 'active' : ''}`} onClick={() => setCategory('')}>不限</button>
                {CATEGORIES.map(c => (
                  <button key={c} className={`chip ${category === c ? 'active' : ''}`} onClick={() => setCategory(c)}>{c}</button>
                ))}
              </div>
            </div>

            <div className="field">
              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={online}
                  onChange={e => setOnline(e.target.checked)}
                />
                <span>联网搜索（不在题库中选题，由AI实时生成）</span>
              </label>
            </div>

            <button className="start-btn" onClick={() => onStart(difficulty, category || undefined, undefined, online)} disabled={loading}>
              {loading ? '准备中...' : '开始游戏'}
            </button>
          </div>
        ) : (
          <PuzzleBrowser onSelect={(id) => onStart(undefined, undefined, id)} loading={loading} />
        )}
      </div>

      <div className="rules-bar">
        <span>主持人回答：<b>是 / 不是 / 是也不是 / 不重要</b></span>
        <span className="dot-sep">·</span>
        <span>最多 <b>30</b> 次提问</span>
        <span className="dot-sep">·</span>
        <span>推理出真相即胜利</span>
      </div>
    </div>
  )
}
