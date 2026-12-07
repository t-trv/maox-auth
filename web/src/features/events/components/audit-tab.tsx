'use client'

import { DataTable, Empty, queryGate, type Column } from '@/components/ui'
import { formatDateTime } from '@/lib'
import { useAudit } from '../hooks/use-audit'

const LABELS: Record<string, string> = { name: 'Tên', type: 'Loại', role: 'Vai trò', role_code: 'Vai trò', email: 'Email', code: 'Mã' }
const detail = (a: unknown) => typeof a === 'object' && a ? Object.entries(a as Record<string, unknown>).filter(([k, v]) => k !== 'source' && v !== null && v !== '').map(([k, v]) => `${LABELS[k] ?? k}: ${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ') : String(a ?? '')

export function AuditTab({ code }: { code: string }) {
  const logs = useAudit(code)
  const wait = queryGate(logs)
  if (wait || !logs.data) return wait
  if (logs.data.length === 0) return <Empty>Chưa có nhật ký.</Empty>
  const columns: Column<(typeof logs.data)[number]>[] = [
    { key: 'action', label: 'Hành động', render: (l) => <>{l.action}<small>{detail(l.after)}</small></> },
    { key: 'actor', label: 'Người làm', render: (l) => l.actor ?? 'hệ thống' },
    { key: 'at', label: 'Lúc', render: (l) => formatDateTime(l.created_at) },
  ]
  return <DataTable columns={columns} rows={logs.data} rowKey={(l) => String(l.id)} />
}
