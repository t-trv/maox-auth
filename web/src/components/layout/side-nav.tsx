'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import type { ReactNode } from 'react'
import { HOME_PATH, ICON_STROKE, NAV, isNavActive } from '@/config'

/** Desktop (từ 1024px): thanh bên dọc gồm thương hiệu, điều hướng, khe `extra` (danh sách app) và khe `footer` (menu người dùng). */
export function SideNav({ footer, extra }: { footer: ReactNode; extra?: ReactNode }) {
  const path = usePathname()
  return (
    <aside className="sidenav">
      <Link href={HOME_PATH} className="brand-block" aria-label="Maox"><span className="wordmark" aria-hidden /></Link>
      <nav aria-label="Điều hướng chính">
        {NAV.map(({ to, label, icon: Glyph }) => (
          <Link key={to} href={to} className={`side-link ${isNavActive(path, to, true) ? 'active' : ''}`} aria-current={isNavActive(path, to, true) ? 'page' : undefined}>
            <Glyph size={20} strokeWidth={ICON_STROKE} aria-hidden />{label}
          </Link>
        ))}
      </nav>
      {extra}
      {footer}
    </aside>
  )
}
