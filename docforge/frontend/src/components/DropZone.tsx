import { useMemo } from 'react'
import { useDropzone } from 'react-dropzone'

type Props = {
  onFiles: (files: File[]) => void
  disabled?: boolean
}

export default function DropZone({ onFiles, disabled }: Props) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    disabled,
    onDrop: (accepted) => onFiles(accepted),
  })

  const hint = useMemo(() => {
    if (isDragActive) {
      return 'Drop files to start conversion'
    }
    return 'Drag files here, or tap to browse'
  }, [isDragActive])

  return (
    <div
      {...getRootProps()}
      className="rounded-2xl border-2 border-dashed border-ember/60 bg-white/80 p-8 text-center transition hover:bg-white"
      aria-label="Upload files"
    >
      <input {...getInputProps()} />
      <p className="text-lg font-semibold text-ink">{hint}</p>
      <p className="mt-2 text-sm text-slate-600">Max 25 MB per file. Multiple files supported for image to PDF.</p>
    </div>
  )
}
