import { useEffect, useMemo, useState } from 'react'

import DropZone from './components/DropZone'
import ProgressBar from './components/ProgressBar'
import { createJob, downloadUrl, getStatus, type ConversionType } from './lib/api'

const options: Array<{ label: string; value: ConversionType }> = [
  { label: 'Image to PDF', value: 'image_to_pdf' },
  { label: 'PDF to DOCX', value: 'pdf_to_docx' },
  { label: 'DOCX to PDF', value: 'docx_to_pdf' },
  { label: 'PDF to Images', value: 'pdf_to_images' },
]

export default function App() {
  const [conversionType, setConversionType] = useState<ConversionType>('image_to_pdf')
  const [files, setFiles] = useState<File[]>([])
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<string>('idle')
  const [error, setError] = useState<string | null>(null)

  const isBusy = useMemo(() => status === 'queued', [status])

  useEffect(() => {
    if (!jobId || status !== 'queued') {
      return
    }

    const timer = setInterval(async () => {
      try {
        const res = await getStatus(jobId)
        setStatus(res.status)
        if (res.status === 'failed') {
          setError(res.error ?? 'Conversion failed')
        }
      } catch {
        setError('Could not fetch conversion status')
      }
    }, 1500)

    return () => clearInterval(timer)
  }, [jobId, status])

  const submit = async () => {
    setError(null)
    if (files.length === 0) {
      setError('Please upload at least one file')
      return
    }

    try {
      const res = await createJob(conversionType, files)
      setJobId(res.job_id)
      setStatus('queued')
    } catch (err) {
      setError((err as Error).message)
    }
  }

  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top,#fff3e6_0%,#ffe4d1_45%,#ffd8c2_100%)] px-4 py-10">
      <div className="mx-auto max-w-3xl rounded-3xl bg-white/80 p-6 shadow-xl backdrop-blur md:p-10">
        <h1 className="font-display text-4xl font-bold text-ink">DocForge</h1>
        <p className="mt-2 text-slate-700">Fast document conversion in your browser. No install required.</p>

        <div className="mt-6 grid grid-cols-1 gap-3 md:grid-cols-2">
          {options.map((option) => (
            <button
              key={option.value}
              className={`rounded-xl px-4 py-3 text-left transition ${
                conversionType === option.value ? 'bg-ink text-white' : 'bg-slate-100 text-ink hover:bg-slate-200'
              }`}
              onClick={() => setConversionType(option.value)}
              type="button"
            >
              {option.label}
            </button>
          ))}
        </div>

        <div className="mt-6">
          <DropZone onFiles={setFiles} disabled={isBusy} />
        </div>

        {files.length > 0 && (
          <p className="mt-3 text-sm text-slate-700">Selected: {files.map((file) => file.name).join(', ')}</p>
        )}

        <button
          className="mt-6 rounded-xl bg-ember px-5 py-3 font-semibold text-white transition hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60"
          disabled={isBusy}
          onClick={submit}
          type="button"
        >
          Start Conversion
        </button>

        {status !== 'idle' && <ProgressBar status={status} />}

        {status === 'done' && jobId && (
          <a
            className="mt-4 inline-block rounded-xl bg-mint px-5 py-3 font-semibold text-white"
            href={downloadUrl(jobId)}
          >
            Download Result
          </a>
        )}

        {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      </div>
    </main>
  )
}
