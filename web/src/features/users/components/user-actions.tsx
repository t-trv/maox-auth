'use client'

import { useState } from 'react'
import { Drawer, Field, Input, RowActions, Select } from '@/components/ui'
import type { Role } from '@/features/rbac'
import { usePatchUser, useSetUserRole } from '../hooks/use-users'
import type { AppUser } from '../types'

export function UserRowActions({ code, user, roles }: { code: string; user: AppUser; roles: Role[] }) {
  const [editing, setEditing] = useState(false)
  const [role, setRole] = useState(user.roles[0] ?? '')
  const [until, setUntil] = useState('')
  const patch = usePatchUser(code)
  const setUserRole = useSetUserRole(code)
  const who = user.name
  const active = user.status === 'active'
  return (
    <>
      <RowActions title={who} actions={[
        { label: 'Đổi vai trò', run: () => setEditing(true) },
        { label: user.is_superuser ? 'Bỏ Super User' : 'Đặt làm Super User', danger: !user.is_superuser,
          confirm: user.is_superuser ? `Bỏ Super User của ${who}? Người này chỉ còn các quyền từ vai trò được gán.` : `CẢNH BÁO: Super User có MỌI quyền ở MỌI nơi trong app này, không cần vai trò nào. Đặt ${who} làm Super User? Thao tác được ghi vào nhật ký.`,
          run: () => patch.mutateAsync({ id: user.id, is_superuser: !user.is_superuser }) },
        { label: active ? 'Khoá' : 'Mở khoá', danger: active, confirm: active ? `Khoá tài khoản ${who}?` : undefined, run: () => patch.mutateAsync({ id: user.id, status: active ? 'locked' : 'active' }) },      ]} />
      {editing && (
        <Drawer title={`Vai trò của ${who}`} submitLabel="Lưu" onClose={() => setEditing(false)}
          onSubmit={() => setUserRole.mutateAsync({ id: user.id, role_code: role || null, expires_at: role && until ? new Date(`${until}T23:59:59`).toISOString() : null })}>
          <Field label="Vai trò (áp cho toàn ứng dụng)">
            <Select value={role} onChange={(e) => setRole(e.target.value)}>
              <option value="">Không có</option>
              {roles.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
            </Select>
          </Field>
          <Field label="Hết hạn vào ngày (không bắt buộc)">
            <Input type="date" value={until} min={new Date().toISOString().slice(0, 10)} onChange={(e) => setUntil(e.target.value)} disabled={!role} />
          </Field>
          <p className="hint">Để trống = không hết hạn. Qua ngày này vai trò tự mất tác dụng.</p>
        </Drawer>
      )}
    </>
  )
}
