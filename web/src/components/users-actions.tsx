'use client'

import { useState } from 'react'
import { call } from '@/api'
import { Drawer, Field, RowActions, Select } from '@/components/ui'
import type { AppUserRow, Role } from '@/types'

export function UserRowActions({ code, user, roles }: { code: string; user: AppUserRow; roles: Role[] }) {
  const [editing, setEditing] = useState(false)
  const [role, setRole] = useState(user.roles[0] ?? '')
  const patch = (json: object) => call('PATCH', `/apps/${code}/users/${user.id}`, json)
  const who = user.email ?? user.username ?? ''
  return (
    <>
      <RowActions title={who} actions={[
        { label: 'Đổi vai trò', run: () => setEditing(true) },
        { label: user.is_superuser ? 'Bỏ superuser' : 'Làm superuser', run: () => patch({ is_superuser: !user.is_superuser }) },
        { label: user.status === 'active' ? 'Khoá' : 'Mở khoá', danger: user.status === 'active', run: () => patch({ status: user.status === 'active' ? 'locked' : 'active' }) },
      ]} />
      {editing && (
        <Drawer title={`Vai trò của ${who}`} submitLabel="Lưu" onClose={() => setEditing(false)}
          onSubmit={() => call('PUT', `/apps/${code}/users/${user.id}/role`, { role_code: role || null })}>
          <Field label="Vai trò (áp cho toàn ứng dụng)">
            <Select value={role} onChange={(e) => setRole(e.target.value)}>
              <option value="">Không có</option>
              {roles.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
            </Select>
          </Field>
        </Drawer>
      )}
    </>
  )
}
