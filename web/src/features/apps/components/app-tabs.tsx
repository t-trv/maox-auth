'use client'

import Link from 'next/link'
import { useEffect, useRef } from 'react'
import { APP_TABS, type AppTab } from '@/config'

/** Các mục của một app dạng chip cuộn ngang; chip đang chọn tự cuộn vào giữa. */
export function AppTabs({ code, active }: { code: string; active: AppTab }) {
  const current = useRef<HTMLAnchorElement>(null)
  useEffect(() => { current.current?.scrollIntoView({ inline: 'center', block: 'nearest' }) }, [active])
  return (
    <nav className="chips" aria-label="Mục của ứng dụng">
      {APP_TABS.map(([t, label]) => (
        <Link key={t} ref={t === active ? current : undefined} href={`/apps/${code}/${t}`} className={`chip ${t === active ? 'active' : ''}`} aria-current={t === active ? 'page' : undefined}>{label}</Link>
      ))}
    </nav>
  )
}
