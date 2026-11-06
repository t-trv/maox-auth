'use client'

import { Button, Drawer, ErrorText, Field, Icon, Input, RowActions } from '@/components/ui'
import { call } from '@/api'
import { useAction } from '@/hooks'
import { useState } from 'react'
import type { Permission, Role } from '@/types'

const NEW_PERM = { type_code: '', action: '', name: '' }
const NEW_ROLE = { code: '', name: '' }

export function AddRoleButtons({ code }: { code: string }) {
  const [open, setOpen] = useState<'perm' | 'role' | null>(null)
  const [np, setNp] = useState(NEW_PERM)
  const [nr, setNr] = useState(NEW_ROLE)
  const addPerm = async () => { await call('POST', `/apps/${code}/permissions`, np); setNp(NEW_PERM) }
  const addRole = async () => { await call('POST', `/apps/${code}/roles`, nr); setNr(NEW_ROLE) }
  return (
    <>
      <Button variant="secondary" onClick={() => setOpen('role')}><Icon name="plus" size={16} />Thêm vai trò</Button>
      <Button onClick={() => setOpen('perm')}><Icon name="plus" size={16} />Thêm quyền</Button>
      {open === 'perm' && (
        <Drawer title="Thêm quyền" onClose={() => setOpen(null)} onSubmit={addPerm}>
          <Field label="Loại (mã)"><Input value={np.type_code} onChange={(e) => setNp({ ...np, type_code: e.target.value })} required /></Field>
          <Field label="Hành động"><Input value={np.action} pattern="[a-z][a-z0-9_]*" onChange={(e) => setNp({ ...np, action: e.target.value })} required /></Field>
          <Field label="Tên quyền"><Input value={np.name} onChange={(e) => setNp({ ...np, name: e.target.value })} required /></Field>
        </Drawer>
      )}
      {open === 'role' && (
        <Drawer title="Thêm vai trò" onClose={() => setOpen(null)} onSubmit={addRole}>
          <Field label="Mã vai trò"><Input value={nr.code} pattern="[a-z][a-z0-9_]*" onChange={(e) => setNr({ ...nr, code: e.target.value })} required /></Field>
          <Field label="Tên vai trò"><Input value={nr.name} onChange={(e) => setNr({ ...nr, name: e.target.value })} required /></Field>
        </Drawer>
      )}
    </>
  )
}

/** Tiêu đề cột vai trò; vai trò tuỳ chỉnh có menu xoá */
export function RoleHead({ code, role }: { code: string; role: Role }) {
  return (
    <span className="row center-row">
      {role.code}
      <RowActions title={role.name} actions={[{ label: 'Xoá vai trò', danger: true, hidden: role.source !== 'custom', run: () => call('DELETE', `/apps/${code}/roles/${role.code}`) }]} />
    </span>
  )
}

export function PermCheckbox({ code, role, perm }: { code: string; role: Role; perm: string }) {
  const [on, setOn] = useState(role.permissions.includes(perm))
  const [busy, setBusy] = useState(false)
  const { error, act } = useAction()
  const toggle = () => act(async () => {
    const next = !on
    setBusy(true)
    try {
      await call('PUT', `/apps/${code}/roles/${role.code}/permissions`, {
        permissions: next ? [...role.permissions, perm] : role.permissions.filter((x) => x !== perm),
      })
      setOn(next)
    } finally {
      setBusy(false)
    }
  })
  return (
    <>
      <input type="checkbox" checked={on} disabled={role.code === 'admin' || busy} onChange={toggle} aria-label={`${role.code}: ${perm}`} />
      <ErrorText error={error} />
    </>
  )
}

/** Mã quyền; quyền tạo tay (custom) có menu xoá */
export function PermLabel({ code, perm }: { code: string; perm: Permission }) {
  return (
    <span className="row">
      {perm.code}
      <RowActions title={perm.code} actions={[{ label: 'Xoá quyền', danger: true, hidden: perm.source !== 'custom', run: () => call('DELETE', `/apps/${code}/permissions/${perm.code}`) }]} />
    </span>
  )
}
