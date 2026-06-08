import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import {
  ArrowLeft, Download, Trash2, FileText, Globe, Hash, BookOpen, Calendar,
} from 'lucide-react'
import { documentsApi } from '../../services/api'
import type { DocumentDetail } from '../../types'
import { StatusBadge } from '../../components/ui/StatusBadge'
import { formatBytes, formatDate, formatNumber } from '../../utils/format'

export function DocumentDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [doc, setDoc] = useState<DocumentDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState(false)

  useEffect(() => {
    if (!id) return
    const load = () =>
      documentsApi.get(Number(id)).then(setDoc).catch(() => navigate('/dashboard'))

    load().finally(() => setLoading(false))

    // Poll while processing
    const interval = setInterval(async () => {
      const current = await documentsApi.get(Number(id)).catch(() => null)
      if (!current) return
      setDoc(current)
      if (current.status !== 'pending' && current.status !== 'processing') clearInterval(interval)
    }, 3000)

    return () => clearInterval(interval)
  }, [id, navigate])

  const handleDownload = async () => {
    if (!doc) return
    const { url } = await documentsApi.downloadUrl(doc.id)
    window.open(url, '_blank')
  }

  const handleDelete = async () => {
    if (!doc || !window.confirm(`Delete "${doc.original_filename}"?`)) return
    setDeleting(true)
    await documentsApi.delete(doc.id)
    navigate('/dashboard')
  }

  if (loading) return <div className="text-center py-20 text-gray-400">Loading…</div>
  if (!doc) return null

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <Link to="/dashboard" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 mb-6">
        <ArrowLeft className="h-4 w-4" /> Back to documents
      </Link>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        {/* Doc header */}
        <div className="p-6 border-b border-gray-100">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="flex-shrink-0 w-10 h-10 bg-brand-100 rounded-lg flex items-center justify-center">
                <FileText className="h-5 w-5 text-brand-600" />
              </div>
              <div>
                <h1 className="text-lg font-semibold text-gray-900">{doc.original_filename}</h1>
                <p className="text-sm text-gray-400">{doc.content_type}</p>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <button
                onClick={handleDownload}
                className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-gray-600 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <Download className="h-4 w-4" /> Download
              </button>
              <button
                onClick={handleDelete}
                disabled={deleting}
                className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-red-600 border border-red-200 rounded-lg hover:bg-red-50 transition-colors disabled:opacity-50"
              >
                <Trash2 className="h-4 w-4" /> Delete
              </button>
            </div>
          </div>
        </div>

        {/* Metadata grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-px bg-gray-100">
          <MetaCell icon={<FileText className="h-4 w-4" />} label="Status">
            <StatusBadge status={doc.status} />
          </MetaCell>
          <MetaCell icon={<Hash className="h-4 w-4" />} label="Size">
            {formatBytes(doc.file_size)}
          </MetaCell>
          <MetaCell icon={<BookOpen className="h-4 w-4" />} label="Words">
            {doc.word_count != null ? formatNumber(doc.word_count) : '—'}
          </MetaCell>
          <MetaCell icon={<Globe className="h-4 w-4" />} label="Language">
            {doc.language?.toUpperCase() ?? '—'}
          </MetaCell>
        </div>

        {/* Timestamps */}
        <div className="px-6 py-3 border-b border-gray-100 flex gap-6 text-xs text-gray-400">
          <span className="flex items-center gap-1">
            <Calendar className="h-3 w-3" /> Uploaded: {formatDate(doc.created_at)}
          </span>
          {doc.processed_at && (
            <span className="flex items-center gap-1">
              <Calendar className="h-3 w-3" /> Processed: {formatDate(doc.processed_at)}
            </span>
          )}
        </div>

        {/* Summary */}
        {doc.summary && (
          <div className="px-6 py-4 border-b border-gray-100">
            <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Summary</h3>
            <p className="text-gray-700 text-sm leading-relaxed">{doc.summary}</p>
          </div>
        )}

        {/* Error */}
        {doc.status === 'failed' && doc.error_message && (
          <div className="px-6 py-4 bg-red-50 border-b border-red-100">
            <h3 className="text-xs font-semibold text-red-500 uppercase tracking-wide mb-1">Processing error</h3>
            <p className="text-red-700 text-sm font-mono">{doc.error_message}</p>
          </div>
        )}

        {/* Extracted text */}
        {doc.extracted_text && (
          <div className="px-6 py-4">
            <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Extracted text</h3>
            <pre className="text-sm text-gray-700 whitespace-pre-wrap font-sans leading-relaxed bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
              {doc.extracted_text}
            </pre>
          </div>
        )}

        {(doc.status === 'pending' || doc.status === 'processing') && (
          <div className="px-6 py-8 text-center text-gray-400 text-sm">
            <div className="inline-block w-6 h-6 border-2 border-brand-500 border-t-transparent rounded-full animate-spin mb-3" />
            <p>Processing document… this page will update automatically.</p>
          </div>
        )}
      </div>
    </div>
  )
}

function MetaCell({ icon, label, children }: {
  icon: React.ReactNode; label: string; children: React.ReactNode
}) {
  return (
    <div className="bg-white p-4">
      <div className="flex items-center gap-1.5 text-gray-400 mb-1">
        {icon}
        <span className="text-xs font-medium">{label}</span>
      </div>
      <div className="text-sm font-medium text-gray-900">{children}</div>
    </div>
  )
}
