'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { APP_TABS, NAV } from '@/config'
import { Icon } from './icon'

const isActive = (path: string, to: string) => path === to || path.startsWith(`${to}/`)

/** Desktop: thanh bên dọc. Điện thoại: thanh dưới cùng, trong một app chỉ hiện các mục của app. */
export function SideNav() {
  const path = usePathname()
  const code = path.match(/^\/apps\/([^/]+)/)?.[1]
  return (
    <nav className={`nav ${code ? 'in-app' : ''}`}>
      {NAV.map((n) => (
        <Link key={n.to} href={n.to} className={`nav-link nav-main ${isActive(path, n.to) && !code ? 'active' : ''}`} aria-label={n.label}>
          <Icon name={n.icon} size={18} /><span>{n.label}</span>
        </Link>
      ))}
      {code && (
        <>
          <p className="nav-label">{code}</p>
          {APP_TABS.map(([tab, label, icon]) => (
            <Link key={tab} href={`/apps/${code}/${tab}`} className={`nav-link ${isActive(path, `/apps/${code}/${tab}`) ? 'active' : ''}`} aria-label={label}>
              <Icon name={icon} size={18} /><span>{label}</span>
            </Link>
          ))}
        </>
      )}
    </nav>
  )
}
