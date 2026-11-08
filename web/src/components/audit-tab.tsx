import { Card, Empty } from '@/components/ui'
import { formatDateTime } from '@/utils'
import { serverApi } from '@/server'
import type { AuditLog } from '@/types'

const LABELS: Record<string, string> = { name: 'Tên', type: 'Loại', role: 'Vai trò', role_code: 'Vai trò', email: 'Email', code: 'Mã' }
const detail = (a: unknown) => typeof a === 'object' && a ? Object.entries(a as Record<string, unknown>).filter(([k, v]) => k !== 'source' && v !== null && v !== '').map(([k, v]) => `${LABELS[k] ?? k}: ${typeof v === 'object' ? JSON.stringify(v) : v}`).join(' · ') : String(a ?? '')

export async function AuditTab({ code }: { code: string }) {
  const logs = await serverApi<AuditLog[]>(`/apps/${code}/audit`)
  return (
    <Card flush>
      {logs.length === 0 ? <Empty>Chưa có nhật ký.</Empty> : (
      <table className="table">
        <thead><tr><th>Thời gian</th><th>Người thực hiện</th><th>Hành động</th><th>Chi tiết</th></tr></thead>
        <tbody>
          {logs.map((l) => (
            <tr key={l.id}>
              <td data-label="Thời gian" className="nowrap">{formatDateTime(l.created_at)}</td>
              <td data-label="Người thực hiện">{l.actor ?? 'hệ thống'}</td>
              <td data-label="Hành động" className="mono">{l.action}</td>
              <td data-label="Chi tiết" className="small break">{detail(l.after)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      )}
    </Card>
  )
}
