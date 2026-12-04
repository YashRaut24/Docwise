import { useState } from 'react'

const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8001').replace(/\/+$/, '')

export function useDocwiseUpload() {
  const [uploading, setUploading] = useState(false)
  const [uploadError, setUploadError] = useState(null)
  const [docInfo, setDocInfo] = useState(null)

  const uploadPdf = async (file) => {
    if (!file) return
    setUploading(true)
    setUploadError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData
      })
      const data = await response.json()

      if (!response.ok || data.error) {
        setUploadError(data.error || 'Upload failed. Please try again.')
        return
      }

      setDocInfo(data)
    } catch {
      setUploadError('Upload failed. Is the backend running?')
    } finally {
      setUploading(false)
    }
  }

  return { uploading, uploadError, docInfo, uploadPdf }
}