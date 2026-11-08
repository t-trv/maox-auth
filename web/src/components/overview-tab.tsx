import { Card } from '@/components/ui'
import { formatDateTime } from '@/utils'
import { serverApi } from '@/server'
import Link from 'next/link'
import type { AppDetail, Permission, Role } from '@/types'

export async function OverviewTab({ code, app }: { code: string; app: AppDetail }) {
  const [roles, perms] = await Promise.all([serverApi<Role[]>(`/apps/${code}/roles`), serverApi<Permission[]>(`/apps/${code}/permissions`)])
  const stats = [
    ['users', 'Người dùng', app.users],
    ['types', 'Tài nguyên', app.entities],
    ['roles', 'Vai trò', roles.length],
    ['permissions', 'Quyền', perms.length],
  ] as const
  return (
    <div className="stack">
      <div className="grid" style={{ marginTop: 0 }}>
        {stats.map(([tab, label, n]) => (
          <Link key={tab} href={`/apps/${code}/${tab}`} className="tile">
            <span className="muted small">{label}</span>
            <span className="tile-title">{n}</span>
          </Link>
        ))}
      </div>
      <Card>
        <p><b>Mã:</b> {app.code}</p>
        {app.description && <p><b>Mô tả:</b> {app.description}</p>}
        <p><b>Tạo lúc:</b> {formatDateTime(app.created_at)}</p>
      </Card>
    </div>
  )
}
