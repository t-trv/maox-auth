'use client'

import { PanelLeft } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import type { ReactNode } from 'react'
import { HOME_PATH, ICON_STROKE, NAV, isNavActive } from '@/config'

/** Thanh bên dọc: thương hiệu, điều hướng, khe `extra` (danh sách app), khe `footer` (menu người dùng). Mobile là ngăn kéo (`inert` khi đóng). */
export function SideNav({ footer, extra, inert, onClose }: { footer: ReactNode; extra?: ReactNode; inert?: boolean; onClose: () => void }) {
  const path = usePathname()
  return (
    <aside id="sidenav" className="sidenav" inert={inert}>
      <div className="side-brand">
        <Link href={HOME_PATH} className="side-brand-link" aria-label="Maox"><span className="wordmark" aria-hidden /></Link>
        <button type="button" className="icon-btn side-close" aria-label="Đóng thanh bên" onClick={onClose}><PanelLeft size={20} strokeWidth={ICON_STROKE} aria-hidden /></button>
      </div>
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
