import { Card, Empty, Pill } from '@/components/ui'
import { formatDateTime } from '@/utils'
import { serverApi } from '@/server'
import type { AppUserRow } from '@/types'
import { UserRowActions } from './users-actions'

export async function UsersTab({ code }: { code: string }) {
  const users = await serverApi<AppUserRow[]>(`/apps/${code}/users`)
  return (
    <Card flush>
      {users.length === 0 ? <Empty>Chưa có người dùng.</Empty> : (
      <table className="table">
        <thead><tr><th>Tài khoản</th><th>Trạng thái</th><th>Đăng nhập cuối</th><th /></tr></thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td data-label="Tài khoản">{u.email ?? u.username} {u.is_superuser && <Pill tone="amber">superuser</Pill>}</td>
              <td data-label="Trạng thái"><Pill tone={u.status === 'active' ? 'green' : 'red'}>{u.status === 'active' ? 'Hoạt động' : 'Đã khoá'}</Pill></td>
              <td data-label="Đăng nhập cuối">{u.last_login_at ? formatDateTime(u.last_login_at) : '—'}</td>
              <td className="actions"><UserRowActions code={code} user={u} /></td>
            </tr>
          ))}
        </tbody>
      </table>
      )}
    </Card>
  )
}
