'use client'

import Link from 'next/link'
import { Card, queryGate } from '@/components/ui'
import { usePermissions, useRoles } from '@/features/rbac'
import { formatDateTime } from '@/lib'
import type { AppDetail } from '../types'

export function OverviewTab({ code, app }: { code: string; app: AppDetail }) {
  const roles = useRoles(code)
  const perms = usePermissions(code)
  const wait = queryGate(roles, perms)
  if (wait || !roles.data || !perms.data) return wait
  const stats = [
    ['users', 'Người dùng', app.users],
    ['resources', 'Tài nguyên', app.entities],
    ['access', 'Vai trò', roles.data.length],
    ['access', 'Quyền', perms.data.length],
  ] as const
  return (
    <>
      <div className="stats">
        {stats.map(([tab, label, n]) => (
          <Link key={tab} href={`/apps/${code}/${tab}`} className="stat">
            {label}
            <b>{n}</b>
          </Link>
        ))}
      </div>
      <Card>
        <dl className="kv">
          <dt>Mã ứng dụng</dt><dd>{app.code}</dd>
          {app.description && <><dt>Mô tả</dt><dd>{app.description}</dd></>}
          <dt>Tạo lúc</dt><dd>{formatDateTime(app.created_at)}</dd>
        </dl>
      </Card>
    </>
  )
}
