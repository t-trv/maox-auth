import type { ReactNode } from 'react'
import { AppShell } from '@/components'
import { UserMenu } from '@/features/auth'
import { AuthProvider } from '@/providers'

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <AuthProvider>
      <AppShell sidebarFooter={<UserMenu />}>{children}</AppShell>
    </AuthProvider>
  )
}
