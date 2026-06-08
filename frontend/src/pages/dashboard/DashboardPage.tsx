import { useState, useEffect, useCallback } from 'react'
import { Link } from 'react-router-dom'
import {
  FileText, Upload, CheckCircle, Clock, AlertCircle, BarChart3,
} from 'lucide-react'
import { documentsApi } from '../../services/api'
import type { DocumentListItem, DocumentStats } from '../../types'
import { StatusBadge } from '../../components/ui/StatusBadge'
import { formatBytes, formatDate, formatNumber } from '../../utils/format'
import { UploadModal } from './UploadModal'

export function DashboardPage() {
  const [documents, setDocuments] = useState<DocumentListItem[]>([])
  const [stats, setStats] = useState<DocumentStats | null>(null)
  const [showUpload, setShowUpload] = useState(false)
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async () => {
    try {
      const [docs, s] = await Promise.all([
        documentsApi.list({ limit: 50 }),
        documentsApi.stats(),
      ])
      setDocuments(docs)
      setStats(s)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { refresh() }, [refresh])

  // Poll while any document is pending/processing
  useEffect(() => {
    const hasActive = documents.some(
      (d) => d.status === 'pending' || d.status === 'processing'
    )
    if (!hasActive) return
    const id = setInterval(refresh, 3000)
    return () => clearInterval(id)
  }, [documents, refresh])

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Documents</h1>
          <p className="text-gray-500 text-sm mt-0.5">Upload and analyze your documents</p>
        </div>
        <button
          onClick={() => setShowUpload(true)}
          className="flex items-center gap-2 bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition-colors"
        >
          <Upload className="h-4 w-4" />
          Upload Document
        </button>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
          <StatCard icon={<FileText className="h-5 w-5 text-brand-600" />} label="Total" value={stats.total_documents} />
          <StatCard icon={<CheckCircle className="h-5 w-5 text-green-500" />} label="Completed" value={stats.completed} />
          <StatCard icon={<Clock className="h-5 w-5 text-yellow-500" />} label="Processing" value={stats.pending + stats.processing} />
          <StatCard icon={<BarChart3 className="h-5 w-5 text-purple-500" />} label="Total Words" value={formatNumber(stats.total_words)} />
        </div>
      )}

      {/* Documents table */}
      {loading ? (
        <div className="text-center py-20 text-gray-400">Loading…</div>
      ) : documents.length === 0 ? (
        <EmptyState onUpload={() => setShowUpload(true)} />
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100 bg-gray-50 text-left">
                <th className="px-4 py-3 font-medium text-gray-500">File</th>
                <th className="px-4 py-3 font-medium text-gray-500">Status</th>
                <th className="px-4 py-3 font-medium text-gray-500 hidden sm:table-cell">Size</th>
                <th className="px-4 py-3 font-medium text-gray-500 hidden md:table-cell">Words</th>
                <th className="px-4 py-3 font-medium text-gray-500 hidden lg:table-cell">Uploaded</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {documents.map((doc) => (
                <tr key={doc.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3">
                    <Link
                      to={`/documents/${doc.id}`}
                      className="font-medium text-brand-600 hover:underline truncate block max-w-[200px] sm:max-w-xs"
                    >
                      {doc.original_filename}
                    </Link>
                    <span className="text-xs text-gray-400">{doc.content_type}</span>
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={doc.status} />
                  </td>
                  <td className="px-4 py-3 text-gray-500 hidden sm:table-cell">
                    {formatBytes(doc.file_size)}
                  </td>
                  <td className="px-4 py-3 text-gray-500 hidden md:table-cell">
                    {doc.word_count != null ? formatNumber(doc.word_count) : '—'}
                  </td>
                  <td className="px-4 py-3 text-gray-400 hidden lg:table-cell text-xs">
                    {formatDate(doc.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showUpload && (
        <UploadModal
          onClose={() => setShowUpload(false)}
          onSuccess={() => { setShowUpload(false); refresh() }}
        />
      )}
    </div>
  )
}

function StatCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: number | string }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <div className="flex items-center gap-2 mb-1">{icon}<span className="text-xs text-gray-500 font-medium">{label}</span></div>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
    </div>
  )
}

function EmptyState({ onUpload }: { onUpload: () => void }) {
  return (
    <div className="text-center py-20 bg-white rounded-xl border border-dashed border-gray-300">
      <FileText className="mx-auto h-12 w-12 text-gray-300 mb-4" />
      <h3 className="text-gray-900 font-medium mb-1">No documents yet</h3>
      <p className="text-gray-400 text-sm mb-6">Upload your first document to get started</p>
      <button
        onClick={onUpload}
        className="inline-flex items-center gap-2 bg-brand-600 text-white px-5 py-2 rounded-lg text-sm font-medium hover:bg-brand-700 transition-colors"
      >
        <Upload className="h-4 w-4" />
        Upload Document
      </button>
    </div>
  )
}
