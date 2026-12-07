'use client'

import { useState } from 'react'
import { DataTable, DetailDrawer, Empty, List, ListRow, Pill, UrlSearch, queryGate, type Column } from '@/components/ui'
import { useRoles } from '@/features/rbac'
import { formatDateTime } from '@/lib'
import { useAppUsers, useUserRoles } from '../hooks/use-users'
import type { AppUser } from '../types'

/** Mọi vai trò của người này: toàn ứng dụng và theo từng nút, kèm hạn nếu có. */
function RolesByNode({ code, id }: { code: string; id: string }) {
  const roles = useUserRoles(code, id)
  const wait = queryGate(roles)
  if (wait || !roles.data) return wait
  if (roles.data.length === 0) return <Empty>Chưa có vai trò nào.</Empty>
  return (
    <List>
      {roles.data.map((r) => (
        <ListRow key={r.id} title={r.role_name}
          sub={`${r.entity_name ? `Trên “${r.entity_name}”` : 'Toàn ứng dụng'}${r.expires_at ? ` · ${r.expired ? 'đã hết hạn' : 'hết hạn'} ${formatDateTime(r.expires_at)}` : ''}`}
          meta={r.expired && <Pill tone="red">Hết hạn</Pill>} />
      ))}
    </List>
  )
}
import { UserRowActions } from './user-actions'

/** Chi tiết một người dùng (mở khi bấm dòng). */
function UserDetail({ code, user, roleNames, onClose }: { code: string; user: AppUser; roleNames: string; onClose: () => void }) {
  const active = user.status === 'active'
  return (
    <DetailDrawer title={user.name} onClose={onClose}>
      <dl className="kv">
        <dt>Họ và tên</dt><dd>{user.name}</dd>
        <dt>Email</dt><dd>{user.email}</dd>
        <dt>Mã người dùng</dt><dd>{user.id}</dd>
        <dt>Vai trò</dt><dd>{roleNames}</dd>
        <dt>Trạng thái</dt><dd>{active ? 'Hoạt động' : 'Đã khoá'}</dd>
        <dt>Super User</dt><dd>{user.is_superuser ? 'Có' : 'Không'}</dd>
        <dt>Phải đổi mật khẩu</dt><dd>{user.must_change_password ? 'Có' : 'Không'}</dd>
        <dt>Ngày tạo</dt><dd>{formatDateTime(user.created_at)}</dd>
        <dt>Đăng nhập cuối</dt><dd>{user.last_login_at ? formatDateTime(user.last_login_at) : 'Chưa đăng nhập'}</dd>
      </dl>
      <h2 className="group-label">Vai trò theo từng nút</h2>
      <RolesByNode code={code} id={user.id} />
    </DetailDrawer>
  )
}

export const UsersTab = ({ code, q }: { code: string; q?: string }) => <ActiveList code={code} q={q ?? ''} />

function ActiveList({ code, q }: { code: string; q: string }) {
  const users = useAppUsers(code)
  const roles = useRoles(code)
  const [open, setOpen] = useState<AppUser | null>(null)
  const wait = queryGate(users, roles)
  if (wait || !users.data || !roles.data) return wait
  if (users.data.length === 0) return <Empty>Chưa có người dùng.</Empty>
  const roleName = (c: string) => roles.data.find((r) => r.code === c)?.name ?? c
  const roleNames = (u: AppUser) => (u.roles.length ? u.roles.map(roleName).join(', ') : 'Chưa có vai trò')
  const columns: Column<AppUser>[] = [
    { key: 'user', label: 'Người dùng', render: (u) => <>{u.name}<small>{u.email}</small></> },
    { key: 'roles', label: 'Vai trò', render: roleNames },
    { key: 'status', label: 'Trạng thái', render: (u) => <>{u.status === 'active' ? <Pill tone="green">Hoạt động</Pill> : <Pill tone="red">Đã khoá</Pill>}{u.is_superuser && <Pill tone="amber">Super User</Pill>}</> },
    { key: 'login', label: 'Đăng nhập cuối', render: (u) => (u.last_login_at ? formatDateTime(u.last_login_at) : 'Chưa đăng nhập') },
  ]
  const needle = q.trim().toLowerCase()
  const shown = needle ? users.data.filter((u) => [u.name, u.email, roleNames(u)].some((v) => v.toLowerCase().includes(needle))) : users.data
  return (
    <>
      <div className="toolbar"><UrlSearch placeholder="Tìm theo tên, email, vai trò" /></div>
      {shown.length === 0 ? <Empty>Không có người dùng nào khớp “{q}”.</Empty> : (
        <DataTable columns={columns} rows={shown} rowKey={(u) => u.id} onRowClick={setOpen}
          actions={(u) => <UserRowActions code={code} user={u} roles={roles.data} />} />
      )}
      {open && <UserDetail code={code} user={open} roleNames={roleNames(open)} onClose={() => setOpen(null)} />}
    </>
  )
}
