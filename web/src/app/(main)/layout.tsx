import type { ReactNode } from 'react'
import { Sidebar } from '@/components'

export default function MainLayout({ children }: { children: ReactNode }) {
  return (
    <div className="shell">
      <Sidebar />
      <main className="page">{children}</main>
    </div>
  )
}
