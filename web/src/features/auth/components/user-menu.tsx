'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Avatar } from '@/components/ui'
import { ME_PATH } from '@/config'
import { displayName } from '@/lib'
import { useCurrentUser } from '../hooks/use-current-user'

/** Chân sidebar (desktop): người dùng hiện tại; bấm vào mở trang tài khoản (có đăng xuất). */
export function UserMenu() {
  const { data: me } = useCurrentUser()
  const active = usePathname() === ME_PATH
  const name = me ? displayName(me) : ''
  return (
    <Link href={ME_PATH} className={`side-user ${active ? 'active' : ''}`} aria-current={active ? 'page' : undefined} aria-label={`Tài khoản: ${name}`}>
      <Avatar name={name} src={me?.avatar_url} />
      <span className="row-text"><b>{name}</b><small>{me?.email ?? ''}</small></span>
    </Link>
  )
}
