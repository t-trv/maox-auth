'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { ICON_STROKE, MOBILE_NAV, isNavActive } from '@/config'

/** Điện thoại/tablet: thanh điều hướng dưới cùng (ẩn từ 1024px, nơi sidebar thay thế). */
export function BottomTabs() {
  const path = usePathname()
  return (
    <nav className="tabbar" aria-label="Điều hướng chính">
      {MOBILE_NAV.map(({ to, label, icon: Glyph, active }) => {
        const on = active ? active(path) : isNavActive(path, to)
        return (
          <Link key={to} href={to} className={`tab-link ${on ? 'active' : ''}`} aria-current={on ? 'page' : undefined}>
            <Glyph size={22} strokeWidth={ICON_STROKE} aria-hidden /><span>{label}</span>
          </Link>
        )
      })}
    </nav>
  )
}
