'use client'

import { Button, Check, Drawer, Field, Icon, Input, RowActions } from '@/components/ui'
import { call } from '@/api'
import { useState } from 'react'
import type { ResourceType } from '@/types'

const EMPTY = { code: '', name: '', is_container: false, parents: '' }

export function AddTypeButton({ code }: { code: string }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const create = async () => {
    await call('POST', `/apps/${code}/types`, {
      code: v.code, name: v.name, is_container: v.is_container, allowed_parent_types: v.parents ? v.parents.split(',').map((s) => s.trim()) : null,
    })
    setV(EMPTY)
  }
  return (
    <>
      <Button onClick={() => setOpen(true)}><Icon name="plus" size={16} />Thêm loại</Button>
      {open && (
        <Drawer title="Thêm loại tài nguyên" onClose={() => setOpen(false)} onSubmit={create}>
          <Field label="Mã"><Input value={v.code} pattern="[a-z][a-z0-9_]*" onChange={(e) => setV({ ...v, code: e.target.value })} required /></Field>
          <Field label="Tên"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
          <Field label="Nằm trong (cách nhau bằng dấu phẩy)"><Input value={v.parents} placeholder="space" onChange={(e) => setV({ ...v, parents: e.target.value })} /></Field>
          <Check label="Là container (chứa được tài nguyên con)" checked={v.is_container} onChange={(e) => setV({ ...v, is_container: e.target.checked })} />
        </Drawer>
      )}
    </>
  )
}

export function TypeRowActions({ code, type }: { code: string; type: ResourceType }) {
  const url = `/apps/${code}/types/${type.code}`
  return (
    <RowActions title={type.name} actions={[
      { label: type.archived_at ? 'Dùng lại' : 'Ngừng dùng', run: () => call('PATCH', url, { archived: !type.archived_at }) },
      { label: 'Xoá', danger: true, hidden: type.source === 'builtin', run: () => call('DELETE', url) },
    ]} />
  )
}
