'use client'

import { Building2, ChevronRight, KeyRound, LogOut } from 'lucide-react'
import { useRef, useState } from 'react'
import { PageHeader } from '@/components'
import { Avatar, Button, Card, List, ListRow, queryGate } from '@/components/ui'
import { ICON_STROKE } from '@/config'
import { displayName, errorMessage } from '@/lib'
import { useLogout } from '../hooks/use-auth-actions'
import { useRemoveAvatar, useSetAvatar } from '../hooks/use-avatar'
import { useCurrentUser } from '../hooks/use-current-user'
import { PasswordDrawer } from './password-card'

/** Trang tài khoản (/me): thẻ tài khoản + các nhóm dòng (tổ chức, tài khoản: đổi mật khẩu, đăng xuất). */
export function Profile() {
  const me = useCurrentUser()
  const logout = useLogout()
  const [changing, setChanging] = useState(false)
  const wait = queryGate(me)
  const header = <PageHeader title="Tài khoản" />
  if (wait || !me.data) return <>{header}{wait}</>
  const name = displayName(me.data)
  const icon = (G: typeof KeyRound) => <Avatar icon={G} />
  return (
    <>
      {header}
      <AccountCard name={name} email={me.data.email} avatar={me.data.avatar_url} />
      {!!me.data.tenants?.length && (
        <>
          <p className="group-label">Tổ chức</p>
          <List>{me.data.tenants.map((t) => <ListRow key={t.id} leading={icon(Building2)} title={t.name} />)}</List>
        </>
      )}
      <p className="group-label">Tài khoản</p>
      <List>
        <ListRow leading={icon(KeyRound)} title="Đổi mật khẩu" meta={<ChevronRight size={18} strokeWidth={ICON_STROKE} aria-hidden />} onClick={() => setChanging(true)} />
        <ListRow leading={icon(LogOut)} title="Đăng xuất" danger onClick={logout} />
      </List>
      {changing && <PasswordDrawer onClose={() => setChanging(false)} />}
    </>
  )
}

/** Thẻ tài khoản: ảnh đại diện (đổi / xoá) + tên + email. */
function AccountCard({ name, email, avatar }: { name: string; email: string; avatar?: string | null }) {
  const input = useRef<HTMLInputElement>(null)
  const set = useSetAvatar()
  const remove = useRemoveAvatar()
  const busy = set.isPending || remove.isPending
  const error = set.error ?? remove.error
  return (
    <Card>
      <div className="account">
        <Avatar name={name} src={avatar} className="avatar-lg" />
        <div className="account-text"><b>{name}</b><small>{email}</small></div>
      </div>
      <div className="account-actions">
        <input ref={input} type="file" accept="image/jpeg,image/png,image/webp" hidden
          onChange={(e) => { const f = e.target.files?.[0]; e.target.value = ''; if (f) { remove.reset(); set.mutate(f) } }} />
        <Button variant="secondary" disabled={busy} onClick={() => input.current?.click()}>{set.isPending ? 'Đang tải ảnh lên…' : avatar ? 'Đổi ảnh đại diện' : 'Thêm ảnh đại diện'}</Button>
        {avatar && <Button variant="secondary" disabled={busy} onClick={() => { set.reset(); remove.mutate() }}>{remove.isPending ? 'Đang xoá…' : 'Xoá ảnh'}</Button>}
      </div>
      {error && <p className="error-text" role="alert">{errorMessage(error)}</p>}
    </Card>
  )
}
