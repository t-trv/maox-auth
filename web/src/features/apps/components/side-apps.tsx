'use client'

import { Plus } from 'lucide-react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { ICON_STROKE, NEW_APP_HREF } from '@/config'
import { useApps } from '../hooks/use-apps'

/** Danh sách app trong sidebar (desktop): bấm là vào app; app đang mở được tô sáng. */
export function SideApps() {
  const path = usePathname()
  const apps = useApps()
  return (
    <section className="side-apps" aria-labelledby="side-apps-title">
      <div className="side-apps-head">
        <h2 id="side-apps-title">Ứng dụng</h2>
        <Link href={NEW_APP_HREF} className="icon-btn icon-btn-sm" aria-label="Tạo ứng dụng" title="Tạo ứng dụng">
          <Plus size={18} strokeWidth={ICON_STROKE} aria-hidden />
        </Link>
      </div>
      {apps.isPending ? <p className="side-note" role="status">Đang tải…</p>
        : apps.error ? <p className="side-note">Không tải được danh sách ứng dụng.</p>
        : apps.data.length === 0 ? <p className="side-note">Chưa có ứng dụng.</p>
        : (
          <ul>
            {apps.data.map((a) => {
              const active = path.startsWith(`/apps/${a.code}/`) || path === `/apps/${a.code}`
              return (
                <li key={a.code}>
                  <Link href={`/apps/${a.code}/overview`} className={`side-app ${active ? 'active' : ''}`} aria-current={active ? 'page' : undefined} title={a.name}>
                    <span className="side-app-mark" aria-hidden>{a.name.trim().charAt(0).toUpperCase()}</span>
                    <span className="side-app-name">{a.name}</span>
                    {a.status !== 'active' && <span className="side-app-paused">Tạm dừng</span>}
                  </Link>
                </li>
              )
            })}
          </ul>
        )}
    </section>
  )
}
