'use client'

import { History } from 'lucide-react'
import { Avatar, Empty, List, ListRow, queryGate } from '@/components/ui'
import { formatDateTime } from '@/lib'
import { useAudit } from '../hooks/use-audit'

const LABELS: Record<string, string> = { name: 'Tên', type: 'Loại', role: 'Vai trò', role_code: 'Vai trò', email: 'Email', code: 'Mã' }
const detail = (a: unknown) => typeof a === 'object' && a ? Object.entries(a as Record<string, unknown>).filter(([k, v]) => k !== 'source' && v !== null && v !== '').map(([k, v]) => `${LABELS[k] ?? k}: ${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ') : String(a ?? '')

export function AuditTab({ code }: { code: string }) {
  const logs = useAudit(code)
  const wait = queryGate(logs)
  if (wait || !logs.data) return wait
  if (logs.data.length === 0) return <Empty>Chưa có nhật ký.</Empty>
  return (
    <List>
      {logs.data.map((l) => (
        <ListRow key={l.id} leading={<Avatar icon={History} />} title={l.action} sub={`${l.actor ?? 'hệ thống'} · ${detail(l.after)}`} meta={formatDateTime(l.created_at)} />
      ))}
    </List>
  )
}
