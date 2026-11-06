'use client'

import { call } from '@/api'
import { RowActions } from '@/components/ui'
import type { AppUserRow } from '@/types'

export function UserRowActions({ code, user }: { code: string; user: AppUserRow }) {
  const patch = (json: object) => call('PATCH', `/apps/${code}/users/${user.id}`, json)
  return (
    <RowActions title={user.email ?? user.username ?? ''} actions={[
      { label: user.is_superuser ? 'Bỏ superuser' : 'Làm superuser', run: () => patch({ is_superuser: !user.is_superuser }) },
      { label: user.status === 'active' ? 'Khoá' : 'Mở khoá', danger: user.status === 'active', run: () => patch({ status: user.status === 'active' ? 'locked' : 'active' }) },
    ]} />
  )
}
