'use client'

import { Plus } from 'lucide-react'
import { useState } from 'react'
import { AddButton, Check, DetailDrawer, Drawer, Field, Input, Pill, RowActions } from '@/components/ui'
import { ACTION_VI, SOURCE_LABEL } from '@/config'
import { parseForm } from '@/lib'
import { useAddType, useArchiveType, useDeleteType } from '../hooks/use-rbac'
import { typeSchema } from '../schemas'
import type { ResourceType } from '../types'

const EMPTY = { code: '', name: '', is_container: false, parents: '', attrs: '' }

export function AddTypeButton({ code }: { code: string }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const add = useAddType(code)
  const create = async () => {
    await add.mutateAsync(parseForm(typeSchema, v))
    setV(EMPTY)
  }
  return (
    <>
      <AddButton label="Thêm loại" Glyph={Plus} onClick={() => setOpen(true)} />
      {open && (
        <Drawer title="Thêm loại tài nguyên" onClose={() => setOpen(false)} onSubmit={create}>
          <Field label="Mã"><Input value={v.code} pattern="[a-z][a-z0-9_]*" onChange={(e) => setV({ ...v, code: e.target.value })} required /></Field>
          <Field label="Tên"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
          <Field label="Nằm trong (cách nhau bằng dấu phẩy)"><Input value={v.parents} placeholder="space" onChange={(e) => setV({ ...v, parents: e.target.value })} /></Field>
          <Field label="Thuộc tính (mã:Nhãn, cách nhau bằng dấu phẩy)"><Input value={v.attrs} placeholder="deadline:Hạn chót, status:Trạng thái" onChange={(e) => setV({ ...v, attrs: e.target.value })} /></Field>
          <Check label="Là container (chứa được tài nguyên con)" checked={v.is_container} onChange={(e) => setV({ ...v, is_container: e.target.checked })} />
        </Drawer>
      )}
    </>
  )
}

export function TypeRowActions({ code, type }: { code: string; type: ResourceType }) {
  const archive = useArchiveType(code)
  const remove = useDeleteType(code)
  return (
    <RowActions title={type.name} actions={[
      { label: type.archived_at ? 'Dùng lại' : 'Ngừng dùng', run: () => archive.mutateAsync({ type: type.code, archived: !type.archived_at }) },
      { label: 'Xoá', danger: true, hidden: type.source !== 'custom', confirm: `Xoá loại "${type.name}"?`, run: () => remove.mutateAsync(type.code) },
    ]} />
  )
}

/** Sheet chi tiết đầy đủ của một loại tài nguyên (danh sách chỉ hiện tóm tắt). */
export function TypeDetail({ type, actions, onClose }: { type: ResourceType; actions: string[]; onClose: () => void }) {
  const list = (items: string[]) => items.length ? <span className="pills">{items.map((i) => <Pill key={i}>{i}</Pill>)}</span> : <span className="muted">—</span>
  return (
    <DetailDrawer title={type.name} onClose={onClose}>
      <dl className="kv">
        <dt>Mã</dt><dd>{type.code}</dd>
        <dt>Nguồn</dt><dd>{SOURCE_LABEL[type.source] ?? type.source}</dd>
        <dt>Đặc điểm</dt><dd>{type.is_container || type.archived_at ? <span className="pills">{type.is_container && <Pill>chứa con</Pill>}{type.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}</span> : <span className="muted">—</span>}</dd>
        <dt>Nằm trong</dt><dd>{type.allowed_parent_types ? list(type.allowed_parent_types) : <span className="muted">Đặt ở đâu cũng được</span>}</dd>
        <dt>Thuộc tính</dt><dd>{list(type.attr_schema.map((f) => (f.label && f.label !== f.key ? `${f.label} (${f.key})` : f.key)))}</dd>
        <dt>Quyền</dt><dd>{list(actions.map((a) => `${ACTION_VI[a] ?? a} (${type.code}:${a})`))}</dd>
      </dl>
    </DetailDrawer>
  )
}
