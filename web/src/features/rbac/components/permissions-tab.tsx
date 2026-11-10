'use client'

import { Lock } from 'lucide-react'
import { useState, type CSSProperties } from 'react'
import { Empty, UrlSearch, queryGate } from '@/components/ui'
import { usePermissions, useResourceTypes, useRoles } from '../hooks/use-rbac'
import type { Permission, Role } from '../types'
import { AddPermissionButton, PermDetail, PermToggle } from './permission-actions'

const typeCode = (p: Permission) => p.code.split(':')[0]

/** Một quyền: bấm tên để xem chi tiết; bên dưới (mobile) hoặc bên phải (desktop) là công tắc theo từng vai trò. */
function PermRow({ code, perm, typeName, roles }: { code: string; perm: Permission; typeName: string; roles: Role[] }) {
  const [open, setOpen] = useState(false)
  return (
    <li className="perm">
      <button type="button" className="row-text" onClick={() => setOpen(true)}>
        <b>{perm.name}</b>
        <small>{perm.code}</small>
      </button>
      <div className="perm-roles">{roles.map((r) => <PermToggle key={r.code} code={code} role={r} perm={perm.code} />)}</div>
      {open && <PermDetail code={code} perm={perm} typeName={typeName} roles={roles.filter((r) => r.permissions.includes(perm.code) || r.code === 'admin').map((r) => r.name)} onClose={() => setOpen(false)} />}
    </li>
  )
}

export function PermissionsTab({ code, q }: { code: string; q?: string }) {
  const [group, setGroup] = useState('')
  const roles = useRoles(code)
  const all = usePermissions(code)
  const types = useResourceTypes(code)
  const wait = queryGate(roles, all, types)
  if (wait || !roles.data || !all.data || !types.data) return wait
  const typeName = (c: string) => types.data.find((t) => t.code === c)?.name ?? c
  const needle = q?.trim().toLowerCase()
  const found = needle ? all.data.filter((p) => [p.name, p.code, p.description ?? ''].some((v) => v.toLowerCase().includes(needle))) : all.data
  const groups = [...new Set(all.data.map(typeCode))]
  const perms = group ? found.filter((p) => typeCode(p) === group) : found
  const sections = [...new Set(perms.map(typeCode))]
  return (
    <>
      <div className="toolbar">
        <UrlSearch placeholder="Tìm quyền" />
        <AddPermissionButton code={code} />
      </div>
      {groups.length > 1 && (
        <div className="chips">
          {['', ...groups].map((g) => <button key={g} type="button" className={`chip ${g === group ? 'active' : ''}`} onClick={() => setGroup(g)}>{g ? typeName(g) : 'Tất cả'}</button>)}
        </div>
      )}
      <p className="hint"><Lock size={12} aria-hidden /> Vai trò Admin có mọi quyền mặc định; vai trò từ manifest do ứng dụng khách quản lý. Hai loại này không đổi được ở đây.</p>
      {perms.length === 0 ? <Empty>{all.data.length === 0 ? 'Chưa có quyền nào. Ứng dụng khách gửi manifest hoặc tạo quyền thủ công.' : 'Không có quyền nào khớp.'}</Empty> : sections.map((s) => (
        <section key={s} className="stack" style={{ '--n': roles.data.length } as CSSProperties}>
          <h2 className="group-label">{typeName(s)} <span>{s} · {perms.filter((p) => typeCode(p) === s).length} quyền</span></h2>
          <div className="perm-head"><span />{roles.data.map((r) => <span key={r.code}>{r.name}</span>)}</div>
          <ul className="list">
            {perms.filter((p) => typeCode(p) === s).map((p) => (
              <PermRow key={p.code} code={code} perm={p} typeName={typeName(s)} roles={roles.data} />
            ))}
          </ul>
        </section>
      ))}
    </>
  )
}
