type Props = {
  status: string
}

export default function ProgressBar({ status }: Props) {
  const value = status === 'done' ? 100 : status === 'failed' ? 100 : 55
  const color = status === 'failed' ? 'bg-red-500' : 'bg-mint'

  return (
    <div className="mt-5">
      <div className="h-3 w-full rounded-full bg-slate-200">
        <div className={`h-3 rounded-full transition-all duration-500 ${color}`} style={{ width: `${value}%` }} />
      </div>
      <p className="mt-2 text-sm text-slate-700">Status: {status}</p>
    </div>
  )
}
