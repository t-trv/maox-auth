'use client'

import type { ReactNode } from 'react'
import { Loading } from '@/components/ui'
import { useCurrentUser } from '@/features/auth'

/** Chặn vùng đăng nhập cho tới khi biết người dùng: chưa có phiên thì api-client tự chuyển về /login. */
export function AuthProvider({ children }: { children: ReactNode }) {
  const { isPending } = useCurrentUser()
  return isPending ? <Loading /> : <>{children}</>
}
