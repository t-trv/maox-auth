'use client'

import { Button, DetailDrawer, Drawer, ErrorText, Field, Icon, Input, Pill, RowActions } from '@/components/ui'
import { SOURCE_LABEL } from '@/config'
import { call } from '@/api'
import { useAction } from '@/hooks'
import { useState } from 'react'
import type { Permission, Role } from '@/types'

const NEW_PERM = { type_code: '', action: '', name: '', description: '' }
const NEW_ROLE = { code: '', name: '' }

export function AddRoleButtons({ code, only }: { code: string; only: 'role' | 'perm' }) {
  const [open, setOpen] = useState<'perm' | 'role' | null>(null)
  const [np, setNp] = useState(NEW_PERM)
  const [nr, setNr] = useState(NEW_ROLE)
  const addPerm = async () => { await call('POST', `/apps/${code}/permissions`, { ...np, description: np.description.trim() || null }); setNp(NEW_PERM) }
  const addRole = async () => { await call('POST', `/apps/${code}/roles`, nr); setNr(NEW_ROLE) }
  return (
    <>
      {only === 'role'
        ? <Button onClick={() => setOpen('role')}><Icon name="plus" size={16} />Thêm vai trò</Button>
        : <Button onClick={() => setOpen('perm')}><Icon name="plus" size={16} />Thêm quyền</Button>}
      {open === 'perm' && (
        <Drawer title="Thêm quyền" onClose={() => setOpen(null)} onSubmit={addPerm}>
          <Field label="Loại (mã)"><Input value={np.type_code} onChange={(e) => setNp({ ...np, type_code: e.target.value })} required /></Field>
          <Field label="Hành động"><Input value={np.action} pattern="[a-z][a-z0-9_]*" onChange={(e) => setNp({ ...np, action: e.target.value })} required /></Field>
          <Field label="Tên hiển thị"><Input value={np.name} onChange={(e) => setNp({ ...np, name: e.target.value })} required /></Field>
          <Field label="Mô tả (không bắt buộc)"><Input value={np.description} onChange={(e) => setNp({ ...np, description: e.target.value })} /></Field>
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

/** Menu xoá cho vai trò tuỳ chỉnh */
export function RoleMenu({ code, role }: { code: string; role: Role }) {
  return <RowActions title={role.name} actions={[{ label: 'Xoá vai trò', danger: true, hidden: role.source !== 'custom', run: () => call('DELETE', `/apps/${code}/roles/${role.code}`) }]} />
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
      <input type="checkbox" checked={on} disabled={role.code === 'admin' || role.source === 'manifest' || busy} onChange={toggle} aria-label={`${role.code}: ${perm}`} />
      <ErrorText error={error} />
    </>
  )
}

/** Tên quyền bấm được → panel chi tiết (tên, mã, nguồn, mô tả, vai trò đang có quyền, xoá nếu là quyền tự tạo). */
export function PermDetail({ code, perm, typeName, roles }: { code: string; perm: Permission; typeName: string; roles: string[] }) {
  const [open, setOpen] = useState(false)
  const { error, act } = useAction()
  return (
    <>
      <button type="button" className="link-cell" onClick={() => setOpen(true)}>
        <b>{perm.name}</b>
        <span className="muted small">{perm.code}</span>
      </button>
      {open && (
        <DetailDrawer title={perm.name} onClose={() => setOpen(false)}>
          <dl className="kv">
            <dt>Tên hiển thị</dt><dd>{perm.name}</dd>
            <dt>Mã quyền</dt><dd>{perm.code}</dd>
            <dt>Loại tài nguyên</dt><dd>{typeName}</dd>
            <dt>Nguồn</dt><dd>{SOURCE_LABEL[perm.source ?? ''] ?? perm.source}</dd>
            <dt>Mô tả</dt><dd>{perm.description || <span className="muted">Chưa có mô tả</span>}</dd>
            <dt>Vai trò</dt><dd>{roles.length ? <span className="pills">{roles.map((r) => <Pill key={r}>{r}</Pill>)}</span> : <span className="muted">Chưa vai trò nào có quyền này</span>}</dd>
          </dl>
          {perm.source === 'custom' && (
            <>
              <Button variant="danger" onClick={() => act(async () => { await call('DELETE', `/apps/${code}/permissions/${perm.code}`); setOpen(false) })}>Xoá quyền</Button>
              <ErrorText error={error} />
            </>
          )}
        </DetailDrawer>
      )}
    </>
  )
}
