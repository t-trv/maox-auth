'use client'

import { useState } from 'react'
import { Drawer, Field, RowActions, Select } from '@/components/ui'
import type { Role } from '@/features/rbac'
import { useDeleteUser, usePatchUser, usePurgeUser, useRestoreUser, useSetUserRole } from '../hooks/use-users'
import type { AppUser } from '../types'

/** Hành động của người trong thùng rác: khôi phục hoặc xoá vĩnh viễn. */
export function TrashRowActions({ code, user }: { code: string; user: AppUser }) {
  const restore = useRestoreUser(code)
  const purge = usePurgeUser(code)
  const who = user.email ?? user.username ?? ''
  return (
    <RowActions title={who} actions={[
      { label: 'Khôi phục', run: () => restore.mutateAsync(user.id) },
      { label: 'Xoá vĩnh viễn', danger: true, confirm: `Xoá vĩnh viễn ${who}? Không thể khôi phục.`, run: () => purge.mutateAsync(user.id) },
    ]} />
  )
}

export function UserRowActions({ code, user, roles }: { code: string; user: AppUser; roles: Role[] }) {
  const [editing, setEditing] = useState(false)
  const [role, setRole] = useState(user.roles[0] ?? '')
  const patch = usePatchUser(code)
  const setUserRole = useSetUserRole(code)
  const del = useDeleteUser(code)
  const who = user.email ?? user.username ?? ''
  const active = user.status === 'active'
  return (
    <>
      <RowActions title={who} actions={[
        { label: 'Đổi vai trò', run: () => setEditing(true) },
        { label: user.is_superuser ? 'Bỏ Super User' : 'Đặt làm Super User', run: () => patch.mutateAsync({ id: user.id, is_superuser: !user.is_superuser }) },
        { label: active ? 'Khoá' : 'Mở khoá', danger: active, confirm: active ? `Khoá tài khoản ${who}?` : undefined, run: () => patch.mutateAsync({ id: user.id, status: active ? 'locked' : 'active' }) },
        { label: 'Xoá', danger: true, confirm: `Chuyển ${who} vào thùng rác? Người này sẽ bị đăng xuất và không đăng nhập được nữa; có thể khôi phục.`, run: () => del.mutateAsync(user.id) },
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
