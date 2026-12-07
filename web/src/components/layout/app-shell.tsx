import type { ReactNode } from 'react'
import { BottomTabs } from './bottom-tabs'
import { SideNav } from './side-nav'

/** Khung sau đăng nhập: sidebar (desktop) + nội dung + bottom tab (mobile). `sidebarFooter` là menu người dùng, `sidebarExtra` là danh sách app. */
export function AppShell({ sidebarFooter, sidebarExtra, children }: { sidebarFooter: ReactNode; sidebarExtra?: ReactNode; children: ReactNode }) {
  return (
    <div className="shell">
      <SideNav footer={sidebarFooter} extra={sidebarExtra} />
      <main className="main"><div className="page">{children}</div></main>
      <BottomTabs />
    </div>
  )
}
