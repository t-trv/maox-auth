'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import type { ReactNode } from 'react'
import { HOME_PATH, ICON_STROKE, NAV, isNavActive } from '@/config'

/** Desktop (từ 1024px): thanh bên dọc gồm thương hiệu, điều hướng và khe `footer` (menu người dùng). */
export function SideNav({ footer }: { footer: ReactNode }) {
  const path = usePathname()
  return (
    <aside className="sidenav">
      <Link href={HOME_PATH} className="brand-block" aria-label="Maox"><span className="wordmark" aria-hidden /></Link>
      <nav aria-label="Điều hướng chính">
        {NAV.map(({ to, label, icon: Glyph }) => (
          <Link key={to} href={to} className={`side-link ${isNavActive(path, to) ? 'active' : ''}`} aria-current={isNavActive(path, to) ? 'page' : undefined}>
            <Glyph size={20} strokeWidth={ICON_STROKE} aria-hidden />{label}
          </Link>
        ))}
      </nav>
      {footer}
    </aside>
  )
}
