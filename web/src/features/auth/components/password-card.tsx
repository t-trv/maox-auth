'use client'

import { useState } from 'react'
import { Drawer, Field, Input } from '@/components/ui'
import { parseForm } from '@/lib'
import { useChangePassword } from '../hooks/use-auth-actions'
import { PASSWORD_MIN, passwordSchema } from '../schemas'

const EMPTY = { old_password: '', new_password: '' }

/** Sheet "Đổi mật khẩu" ở trang Thêm */
export function PasswordDrawer({ onClose }: { onClose: () => void }) {
  const [v, setV] = useState(EMPTY)
  const change = useChangePassword()
  return (
    <Drawer title="Đổi mật khẩu" submitLabel="Đổi mật khẩu" onClose={onClose} onSubmit={() => change.mutateAsync(parseForm(passwordSchema, v))}>
      <Field label="Mật khẩu hiện tại"><Input type="password" value={v.old_password} onChange={(e) => setV({ ...v, old_password: e.target.value })} autoComplete="current-password" required /></Field>
      <Field label={`Mật khẩu mới (≥ ${PASSWORD_MIN} ký tự)`}><Input type="password" minLength={PASSWORD_MIN} value={v.new_password} onChange={(e) => setV({ ...v, new_password: e.target.value })} autoComplete="new-password" required /></Field>
      <p className="hint">Các thiết bị khác sẽ bị đăng xuất sau khi đổi.</p>
    </Drawer>
  )
}
