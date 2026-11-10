'use client'

import { Plus } from 'lucide-react'
import { useState } from 'react'
import { AddButton, Drawer, Field, Input, RowActions, Select } from '@/components/ui'
import { parseForm } from '@/lib'
import { useAddPolicy, useDeletePolicy, useTogglePolicy } from '../hooks/use-rbac'
import { policySchema } from '../schemas'
import type { Policy } from '../types'

const EMPTY = { name: '', effect: 'deny', role_code: '', from: '', to: '', ips: '' }

export function AddPolicyButton({ code, roles }: { code: string; roles: string[] }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const add = useAddPolicy(code)
  const submit = async () => {
    await add.mutateAsync(parseForm(policySchema, v))
    setV(EMPTY)
  }
  return (
    <>
      <AddButton label="Thêm chính sách" Glyph={Plus} onClick={() => setOpen(true)} />
      {open && (
        <Drawer title="Thêm chính sách" onClose={() => setOpen(false)} onSubmit={submit}>
          <Field label="Tên"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
          <Field label="Kiểu"><Select value={v.effect} onChange={(e) => setV({ ...v, effect: e.target.value })}><option value="deny">Chặn</option><option value="allow">Chỉ cho phép khi</option></Select></Field>
          <Field label="Vai trò"><Select value={v.role_code} onChange={(e) => setV({ ...v, role_code: e.target.value })}><option value="">Mọi người</option>{roles.map((r) => <option key={r}>{r}</option>)}</Select></Field>
          <Field label="Giờ từ"><Input type="time" value={v.from} onChange={(e) => setV({ ...v, from: e.target.value })} /></Field>
          <Field label="Giờ đến"><Input type="time" value={v.to} onChange={(e) => setV({ ...v, to: e.target.value })} /></Field>
          <Field label="Dải IP (CIDR, cách nhau bằng dấu phẩy)"><Input value={v.ips} placeholder="10.0.0.0/8" onChange={(e) => setV({ ...v, ips: e.target.value })} /></Field>
        </Drawer>
      )}
    </>
  )
}

export function PolicyRowActions({ code, policy }: { code: string; policy: Policy }) {
  const toggle = useTogglePolicy(code)
  const remove = useDeletePolicy(code)
  return (
    <RowActions title={policy.name} actions={[
      { label: policy.enabled ? 'Tắt' : 'Bật', run: () => toggle.mutateAsync({ id: policy.id, enabled: !policy.enabled }) },
      { label: 'Xoá', danger: true, confirm: `Xoá chính sách "${policy.name}"?`, run: () => remove.mutateAsync(policy.id) },
    ]} />
  )
}
