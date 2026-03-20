export type ConversionType =
  | 'image_to_pdf'
  | 'pdf_to_docx'
  | 'docx_to_pdf'
  | 'pdf_to_images'

export type JobStatus = {
  job_id: string
  status: 'queued' | 'done' | 'failed'
  error?: string | null
  output_files?: string[] | null
}

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export async function createJob(conversionType: ConversionType, files: File[]): Promise<{ job_id: string }> {
  const formData = new FormData()
  formData.append('conversion_type', conversionType)
  files.forEach((file) => formData.append('files', file))

  const response = await fetch(`${API_BASE}/convert`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || 'Failed to create conversion job')
  }

  return response.json()
}

export async function getStatus(jobId: string): Promise<JobStatus> {
  const response = await fetch(`${API_BASE}/status/${jobId}`)
  if (!response.ok) {
    throw new Error('Status request failed')
  }
  return response.json()
}

export function downloadUrl(jobId: string): string {
  return `${API_BASE}/download/${jobId}`
}
