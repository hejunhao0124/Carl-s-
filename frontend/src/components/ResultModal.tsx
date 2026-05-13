interface Props {
  soupBottom: string
  solved: boolean
  onRestart: () => void
}

export default function ResultModal({ soupBottom, solved, onRestart }: Props) {
  return (
    <div className="modal-overlay">
      <div className="modal-card">
        <h2>{solved ? '恭喜破案' : '汤底揭晓'}</h2>
        <div className="modal-bottom">
          <p>{soupBottom}</p>
        </div>
        <p className="modal-hint">
          {solved ? '你成功推理出了事件的真相！' : '下次加油，真相往往比想象更离奇。'}
        </p>
        <button className="start-btn" onClick={onRestart}>再来一局</button>
      </div>
    </div>
  )
}
