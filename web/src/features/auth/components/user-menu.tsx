'use client'

import { LogOut } from 'lucide-react'
import { Avatar, IconButton } from '@/components/ui'
import { displayName } from '@/lib'
import { useLogout } from '../hooks/use-auth-actions'
import { useCurrentUser } from '../hooks/use-current-user'

/** Chân sidebar (desktop): người dùng hiện tại + nút đăng xuất. */
export function UserMenu() {
  const { data: me } = useCurrentUser()
  const logout = useLogout()
  const name = me ? displayName(me) : ''
  return (
    <div className="side-user">
      <Avatar name={name} />
      <span className="row-text"><b>{name}</b><small>{me?.email ?? ''}</small></span>
      <IconButton icon={LogOut} label="Đăng xuất" soft onClick={logout} />
    </div>
  )
}
