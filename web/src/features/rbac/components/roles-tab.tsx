'use client'

import { ShieldCheck } from 'lucide-react'
import { Avatar, Empty, List, ListRow, queryGate } from '@/components/ui'
import { SOURCE_LABEL } from '@/config'
import { useRoles } from '../hooks/use-rbac'
import { AddRoleButton, RoleMenu } from './role-actions'

export function RolesTab({ code }: { code: string }) {
  const roles = useRoles(code)
  const wait = queryGate(roles)
  if (wait || !roles.data) return wait
  return (
    <>
      <div className="toolbar"><AddRoleButton code={code} /></div>
      {roles.data.length === 0 ? <Empty>Chưa có vai trò nào.</Empty> : (
        <List>
          {roles.data.map((r) => (
            <ListRow key={r.code} leading={<Avatar icon={ShieldCheck} />} title={r.name} sub={`${r.code} · ${SOURCE_LABEL[r.source] ?? r.source}`}
              meta={`${r.permissions.length} quyền`} actions={<RoleMenu code={code} role={r} />} />
          ))}
        </List>
      )}
    </>
  )
}
