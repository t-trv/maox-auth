'use client'

import { useState } from 'react'
import { Drawer, Field, RowActions, Select } from '@/components/ui'
import type { Role } from '@/features/rbac'
import { usePatchUser, useSetUserRole } from '../hooks/use-users'
import type { AppUser } from '../types'

export function UserRowActions({ code, user, roles }: { code: string; user: AppUser; roles: Role[] }) {
  const [editing, setEditing] = useState(false)
  const [role, setRole] = useState(user.roles[0] ?? '')
  const patch = usePatchUser(code)
  const setUserRole = useSetUserRole(code)
  const who = user.email ?? user.username ?? ''
  const active = user.status === 'active'
  return (
    <>
      <RowActions title={who} actions={[
        { label: 'Đổi vai trò', run: () => setEditing(true) },
        { label: user.is_superuser ? 'Bỏ Super User' : 'Đặt làm Super User', run: () => patch.mutateAsync({ id: user.id, is_superuser: !user.is_superuser }) },
        { label: active ? 'Khoá' : 'Mở khoá', danger: active, confirm: active ? `Khoá tài khoản ${who}?` : undefined, run: () => patch.mutateAsync({ id: user.id, status: active ? 'locked' : 'active' }) },
      ]} />
      {editing && (
        <Drawer title={`Vai trò của ${who}`} submitLabel="Lưu" onClose={() => setEditing(false)}
          onSubmit={() => setUserRole.mutateAsync({ id: user.id, role_code: role || null })}>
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
