'use client'

import { DataTable, Empty, queryGate, type Column } from '@/components/ui'
import { SOURCE_LABEL } from '@/config'
import { useRoles } from '../hooks/use-rbac'
import type { Role } from '../types'
import { AddRoleButton, RoleMenu } from './role-actions'

export function RolesTab({ code }: { code: string }) {
  const roles = useRoles(code)
  const wait = queryGate(roles)
  if (wait || !roles.data) return wait
  const columns: Column<Role>[] = [
    { key: 'name', label: 'Vai trò', render: (r) => <>{r.name}<small>{r.code}</small></> },
    { key: 'level', label: 'Cấp', render: (r) => `${r.level}` },
    { key: 'source', label: 'Nguồn', render: (r) => SOURCE_LABEL[r.source] ?? r.source },
    { key: 'perms', label: 'Quyền', render: (r) => `${r.permissions.length} quyền` },
  ]
  return (
    <>
      <div className="toolbar"><AddRoleButton code={code} /></div>
      {roles.data.length === 0 ? <Empty>Chưa có vai trò nào.</Empty> : (
        <DataTable columns={columns} rows={roles.data} rowKey={(r) => r.code} actions={(r) => <RoleMenu code={code} role={r} />} />
      )}
    </>
  )
}
