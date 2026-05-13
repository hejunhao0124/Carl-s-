import SetupForm from '../components/SetupForm'

interface Props {
  onStart: (difficulty?: number, category?: string, puzzleId?: number) => void
  loading: boolean
}

export default function HomePage({ onStart, loading }: Props) {
  return (
    <div className="page home">
      <SetupForm onStart={onStart} loading={loading} />
    </div>
  )
}
