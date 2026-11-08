'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { NAV } from '@/config'
import { Icon } from './icon'

const isActive = (path: string, to: string) => path === to || path.startsWith(`${to}/`)

/** Desktop: thanh bên dọc. Điện thoại: thanh dưới cùng. */
export function SideNav() {
  const path = usePathname()
  return (
    <nav className="nav">
      {NAV.map((n) => (
        <Link key={n.to} href={n.to} className={`nav-link ${isActive(path, n.to) ? 'active' : ''}`} aria-label={n.label}>
          <Icon name={n.icon} size={18} /><span>{n.label}</span>
        </Link>
      ))}
    </nav>
  )
}
