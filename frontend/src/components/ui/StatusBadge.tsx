import { clsx } from 'clsx'
import type { DocumentStatus } from '../../types'
import { STATUS_COLORS, STATUS_LABELS } from '../../utils/format'

interface Props {
  status: DocumentStatus
  className?: string
}

export function StatusBadge({ status, className }: Props) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
        STATUS_COLORS[status],
        className
      )}
    >
      {status === 'processing' && (
        <span className="mr-1.5 h-2 w-2 rounded-full bg-blue-500 animate-pulse" />
      )}
      {STATUS_LABELS[status]}
    </span>
  )
}
