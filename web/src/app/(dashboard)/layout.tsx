import type { ReactNode } from 'react'
import { AppShell } from '@/components'
import { SideApps } from '@/features/apps'
import { UserMenu } from '@/features/auth'
import { AuthProvider } from '@/providers'

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <AuthProvider>
      <AppShell sidebarFooter={<UserMenu />} sidebarExtra={<SideApps />}>{children}</AppShell>
    </AuthProvider>
  )
}
