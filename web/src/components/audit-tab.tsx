import { Card, Empty } from '@/components/ui'
import { formatDateTime } from '@/utils'
import { serverApi } from '@/server'
import type { AuditLog } from '@/types'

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
              <td data-label="Chi tiết" className="mono small break">{l.after ? JSON.stringify(l.after) : ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
      )}
    </Card>
  )
}
