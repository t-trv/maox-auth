'use client'

import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { logoutAction } from '@/actions'
import { LOGIN_PATH } from '@/config'
import { Icon } from './icon'
import { Avatar } from './surface'

export function UserMenu({ name, email }: { name: string; email: string }) {
  const [open, setOpen] = useState(false)
  const [leaving, setLeaving] = useState(false)
  const router = useRouter()
  const logout = async () => {
    await logoutAction()
    router.push(LOGIN_PATH)
  }
  return (
    <div className="user-menu">
      <button className="user-btn" onClick={() => (open ? setLeaving(true) : setOpen(true))} aria-label="Tài khoản"><Avatar name={name} /><span className="user-name"><b>{name}</b><small>{email}</small></span></button>
      {open && (
        <>
          <div className="dropdown-backdrop" onClick={() => setLeaving(true)} />
          <div className={`menu ${leaving ? 'leaving' : ''}`} onAnimationEnd={() => { if (leaving) { setOpen(false); setLeaving(false) } }}>
            <div className="menu-user"><b>{name}</b><span className="muted small">{email}</span></div>
            <button className="action-item danger" onClick={logout}><Icon name="logout" size={16} /> Đăng xuất</button>
          </div>
        </>
      )}
    </div>
  )
}
