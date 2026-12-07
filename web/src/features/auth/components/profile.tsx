'use client'

import { Building2, ChevronRight, KeyRound, LogOut } from 'lucide-react'
import { useState } from 'react'
import { PageHeader } from '@/components'
import { Avatar, List, ListRow, queryGate } from '@/components/ui'
import { ICON_STROKE } from '@/config'
import { displayName } from '@/lib'
import { useLogout } from '../hooks/use-auth-actions'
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
      <List><ListRow leading={<Avatar name={name} />} title={name} sub={me.data.email ?? undefined} /></List>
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
