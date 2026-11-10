'use client'

import { Lock, Plus } from 'lucide-react'
import { useState } from 'react'
import { AddButton, Button, DetailDrawer, Drawer, ErrorText, Field, Input, Pill, Switch } from '@/components/ui'
import { SOURCE_LABEL } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useAddPermission, useDeletePermission, useSetRolePermissions } from '../hooks/use-rbac'
import { permissionSchema } from '../schemas'
import type { Permission, Role } from '../types'

const EMPTY = { type_code: '', action: '', name: '', description: '' }

export function AddPermissionButton({ code }: { code: string }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const add = useAddPermission(code)
  return (
    <>
      <AddButton label="Thêm quyền" Glyph={Plus} onClick={() => setOpen(true)} />
      {open && (
        <Drawer title="Thêm quyền" onClose={() => setOpen(false)} onSubmit={async () => { await add.mutateAsync(parseForm(permissionSchema, v)); setV(EMPTY) }}>
          <Field label="Loại (mã)"><Input value={v.type_code} onChange={(e) => setV({ ...v, type_code: e.target.value })} required /></Field>
          <Field label="Hành động"><Input value={v.action} pattern="[a-z][a-z0-9_]*" onChange={(e) => setV({ ...v, action: e.target.value })} required /></Field>
          <Field label="Tên hiển thị"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
          <Field label="Mô tả (không bắt buộc)"><Input value={v.description} onChange={(e) => setV({ ...v, description: e.target.value })} /></Field>
        </Drawer>
      )}
    </>
  )
}

/** Công tắc quyền × vai trò: bấm là lưu ngay; hiện trạng thái mới trong lúc chờ server. Công tắc khoá luôn kèm lý do. */
export function PermToggle({ code, role, perm }: { code: string; role: Role; perm: string }) {
  const set = useSetRolePermissions(code)
  const locked = role.code === 'admin' ? 'Mặc định, không đổi được' : role.source === 'manifest' ? 'Do manifest quản lý' : ''
  const on = role.permissions.includes(perm)
  const shown = role.code === 'admin' || (set.isPending ? !on : on)
  const toggle = () => set.mutate({ role: role.code, permissions: on ? role.permissions.filter((x) => x !== perm) : [...role.permissions, perm] })
  return (
    <div className="toggle">
      <label className="toggle-row">
        <span className="toggle-name">{role.name}</span>
        {locked && <span className="toggle-note" title={locked}><Lock size={14} aria-hidden /><span>{locked}</span></span>}
        <Switch checked={shown} disabled={!!locked || set.isPending} onChange={toggle} aria-label={`${role.name}: ${perm}${locked ? ` (${locked})` : ''}`} />
      </label>
      <ErrorText error={errorMessage(set.error)} />
    </div>
  )
}

/** Sheet chi tiết quyền (tên, mã, nguồn, mô tả, vai trò đang có quyền, xoá nếu là quyền tự tạo). */
export function PermDetail({ code, perm, typeName, roles, onClose }: { code: string; perm: Permission; typeName: string; roles: string[]; onClose: () => void }) {
  const remove = useDeletePermission(code)
  return (
    <DetailDrawer title={perm.name} onClose={onClose}>
      <dl className="kv">
        <dt>Tên hiển thị</dt><dd>{perm.name}</dd>
        <dt>Mã quyền</dt><dd>{perm.code}</dd>
        <dt>Loại tài nguyên</dt><dd>{typeName}</dd>
        <dt>Nguồn</dt><dd>{SOURCE_LABEL[perm.source] ?? perm.source}</dd>
        <dt>Mô tả</dt><dd>{perm.description || <span className="muted">Chưa có mô tả</span>}</dd>
        <dt>Vai trò</dt><dd>{roles.length ? <span className="pills">{roles.map((r) => <Pill key={r}>{r}</Pill>)}</span> : <span className="muted">Chưa vai trò nào có quyền này</span>}</dd>
      </dl>
      {perm.source === 'custom' && (
        <>
          <Button variant="danger" disabled={remove.isPending} onClick={() => { if (confirm(`Xoá quyền "${perm.name}"?`)) remove.mutate(perm.code, { onSuccess: onClose }) }}>Xoá quyền</Button>
          <ErrorText error={errorMessage(remove.error)} />
        </>
      )}
    </DetailDrawer>
  )
}
