import type { ReactNode } from 'react'
import { AppShell } from '@/components'
import { SideApps } from '@/features/apps'
import { HeaderUser, UserMenu } from '@/features/auth'

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <AppShell sidebarFooter={<UserMenu />} sidebarExtra={<SideApps />} headerEnd={<HeaderUser />}>{children}</AppShell>
  )
}
