import React, { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { uploadFile, getColumns } from '@/api/client'
import { useDashboardStore } from '@/store/dashboardStore'
import { cn } from '@/lib/utils'

export function UploadPage() {
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { setUploadData, setLoading } = useDashboardStore()
  const navigate = useNavigate()

  const handleFile = useCallback(async (file: File) => {
    const validTypes = ['.csv', '.xlsx', '.xls', '.json', '.parquet']
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!validTypes.includes(ext)) {
      setError(`Unsupported file type: ${ext}. Supported: ${validTypes.join(', ')}`)
      return
    }
    setError(null)
    setUploading(true)
    try {
      const result = await uploadFile(file)
      setUploadData(result)
      setLoading(true)
      navigate('/dashboard')
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }, [setUploadData, setLoading, navigate])

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true)
    else if (e.type === 'dragleave') setDragActive(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    const files = e.dataTransfer.files
    if (files?.[0]) handleFile(files[0])
  }, [handleFile])

  const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files?.[0]) handleFile(files[0])
  }, [handleFile])

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4">
      <div className="max-w-lg w-full">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">Trading Analytics Dashboard</h1>
          <p className="text-muted-foreground text-sm">
            Upload your trade data to get professional-grade performance analytics
          </p>
        </div>

        <div
          className={cn(
            "relative border-2 border-dashed rounded-xl p-12 text-center transition-all cursor-pointer",
            dragActive ? "border-primary bg-primary/5" : "border-border hover:border-primary/50",
            uploading && "pointer-events-none opacity-70"
          )}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => document.getElementById('file-upload')?.click()}
        >
          <input
            id="file-upload"
            type="file"
            className="hidden"
            accept=".csv,.xlsx,.xls,.json,.parquet"
            onChange={handleChange}
          />

          {uploading ? (
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="w-12 h-12 text-primary animate-spin" />
              <p className="text-muted-foreground">Uploading and processing...</p>
            </div>
          ) : (
            <div className="flex flex-col items-center gap-3">
              <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center">
                <Upload className="w-8 h-8 text-primary" />
              </div>
              <div>
                <p className="text-foreground font-medium mb-1">
                  Drop your trade file here, or click to browse
                </p>
                <p className="text-muted-foreground text-xs">
                  Supports CSV, Excel (.xlsx), JSON, Parquet
                </p>
              </div>
            </div>
          )}
        </div>

        {error && (
          <div className="mt-4 p-4 bg-red-500/10 border border-red-500/20 rounded-lg flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-400 mt-0.5 shrink-0" />
            <p className="text-sm text-red-400">{error}</p>
          </div>
        )}

        <div className="mt-8 grid grid-cols-2 gap-3">
          {[
            { format: 'CSV', desc: 'Comma-separated values' },
            { format: 'Excel', desc: '.xlsx spreadsheets' },
            { format: 'JSON', desc: 'Structured data' },
            { format: 'Parquet', desc: 'Columnar storage' },
          ].map((f) => (
            <div key={f.format} className="flex items-center gap-2 p-2 rounded-lg bg-muted/30">
              <FileText className="w-4 h-4 text-primary" />
              <div>
                <div className="text-xs font-medium text-foreground">{f.format}</div>
                <div className="text-xs text-muted-foreground">{f.desc}</div>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-6 p-4 bg-primary/5 border border-primary/10 rounded-lg">
          <h3 className="text-sm font-medium text-foreground mb-2">Expected Columns</h3>
          <p className="text-xs text-muted-foreground">
            Your file should contain columns like <code className="text-primary">timestamp</code>,{' '}
            <code className="text-primary">pnl</code>, <code className="text-primary">symbol</code>,{' '}
            <code className="text-primary">side</code>, <code className="text-primary">strategy</code>, etc.
            The system will auto-detect common column names.
          </p>
        </div>
      </div>
    </div>
  )
}
