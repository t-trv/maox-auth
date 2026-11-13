'use client'

import { useState } from 'react'
import { Avatar, DetailDrawer, Empty, List, ListRow, Pill, queryGate } from '@/components/ui'
import { useRoles, type Role } from '@/features/rbac'
import { formatDateTime } from '@/lib'
import { useAppUsers, useTrashUsers } from '../hooks/use-users'
import type { AppUser } from '../types'
import { TrashRowActions, UserRowActions } from './user-actions'

/** Một người dùng: bấm dòng để xem đầy đủ thông tin; hành động phụ ở nút ⋮. */
function UserRow({ code, user, roleNames, roles }: { code: string; user: AppUser; roleNames: string; roles: Role[] }) {
  const [open, setOpen] = useState(false)
  const who = user.email ?? user.username ?? ''
  const active = user.status === 'active'
  return (
    <>
      <ListRow leading={<Avatar name={who} />} title={who} sub={`${roleNames} · ${user.last_login_at ? formatDateTime(user.last_login_at) : 'chưa đăng nhập'}`}
        meta={(!active || user.is_superuser) && <>{!active && <Pill tone="red">Đã khoá</Pill>}{user.is_superuser && <Pill tone="amber">Super User</Pill>}</>}
        onClick={() => setOpen(true)} actions={<UserRowActions code={code} user={user} roles={roles} />} />
      {open && (
        <DetailDrawer title={who} onClose={() => setOpen(false)}>
          <dl className="kv">
            <dt>Tài khoản</dt><dd>{who}</dd>
            <dt>Vai trò</dt><dd>{roleNames}</dd>
            <dt>Trạng thái</dt><dd>{active ? 'Hoạt động' : 'Đã khoá'}</dd>
            <dt>Super User</dt><dd>{user.is_superuser ? 'Có' : 'Không'}</dd>
            <dt>Đăng nhập cuối</dt><dd>{user.last_login_at ? formatDateTime(user.last_login_at) : '—'}</dd>
          </dl>
        </DetailDrawer>
      )}
    </>
  )
}

function TrashList({ code }: { code: string }) {
  const trash = useTrashUsers(code)
  const wait = queryGate(trash)
  if (wait || !trash.data) return wait
  if (trash.data.length === 0) return <Empty>Thùng rác trống.</Empty>
  return (
    <List>
      {trash.data.map((u) => {
        const who = u.email ?? u.username ?? ''
        return <ListRow key={u.id} leading={<Avatar name={who} />} title={who} sub={`Đã xoá ${u.deleted_at ? formatDateTime(u.deleted_at) : ''}`} actions={<TrashRowActions code={code} user={u} />} />
      })}
    </List>
  )
}

export function UsersTab({ code }: { code: string }) {
  const [trash, setTrash] = useState(false)
  return (
    <>
      <div className="chips" role="tablist">
        <button type="button" role="tab" aria-selected={!trash} className={`chip ${!trash ? 'active' : ''}`} onClick={() => setTrash(false)}>Đang dùng</button>
        <button type="button" role="tab" aria-selected={trash} className={`chip ${trash ? 'active' : ''}`} onClick={() => setTrash(true)}>Thùng rác</button>
      </div>
      {trash ? <TrashList code={code} /> : <ActiveList code={code} />}
    </>
  )
}

function ActiveList({ code }: { code: string }) {
  const users = useAppUsers(code)
  const roles = useRoles(code)
  const wait = queryGate(users, roles)
  if (wait || !users.data || !roles.data) return wait
  if (users.data.length === 0) return <Empty>Chưa có người dùng.</Empty>
  const roleName = (c: string) => roles.data.find((r) => r.code === c)?.name ?? c
  return (
    <List>
      {users.data.map((u) => <UserRow key={u.id} code={code} user={u} roles={roles.data} roleNames={u.roles.length ? u.roles.map(roleName).join(', ') : 'Chưa có vai trò'} />)}
    </List>
  )
}
