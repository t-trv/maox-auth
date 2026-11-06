'use client'

import { Button, Drawer, Field, Icon, Input, RowActions, Select } from '@/components/ui'
import { call } from '@/api'
import { useState } from 'react'
import type { Policy } from '@/types'

const EMPTY = { name: '', effect: 'deny', role_code: '', from: '', to: '', ips: '' }

export function AddPolicyButton({ code, roles }: { code: string; roles: string[] }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const submit = async () => {
    const all = [
      ...(v.from && v.to ? [{ attr: 'time', op: 'between', value: [v.from, v.to] }] : []),
      ...(v.ips ? [{ attr: 'ip', op: 'in', value: v.ips.split(',').map((s) => s.trim()) }] : []),
    ]
    await call('POST', `/apps/${code}/policies`, { name: v.name, effect: v.effect, role_code: v.role_code || null, condition: all.length ? { all } : null })
    setV(EMPTY)
  }
  return (
    <>
      <Button onClick={() => setOpen(true)}><Icon name="plus" size={16} />Thêm chính sách</Button>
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
  const url = `/apps/${code}/policies/${policy.id}`
  return (
    <RowActions title={policy.name} actions={[
      { label: policy.enabled ? 'Tắt' : 'Bật', run: () => call('PATCH', url, { enabled: !policy.enabled }) },
      { label: 'Xoá', danger: true, run: () => call('DELETE', url) },
    ]} />
  )
}
