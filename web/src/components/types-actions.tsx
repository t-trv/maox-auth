'use client'

import { Button, Check, DetailDrawer, Drawer, Field, Icon, Input, Pill, RowActions } from '@/components/ui'
import { ACTION_VI, SOURCE_LABEL } from '@/config'
import { call } from '@/api'
import { useState } from 'react'
import type { ResourceType } from '@/types'

const EMPTY = { code: '', name: '', is_container: false, parents: '', attrs: '' }

export function AddTypeButton({ code }: { code: string }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const create = async () => {
    await call('POST', `/apps/${code}/types`, {
      code: v.code, name: v.name, is_container: v.is_container, allowed_parent_types: v.parents ? v.parents.split(',').map((s) => s.trim()) : null,
      attr_schema: v.attrs.split(',').map((s) => s.trim()).filter(Boolean).map((s) => { const [key, ...label] = s.split(':'); return { key: key.trim(), label: label.join(':').trim() || key.trim() } }),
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
          <Field label="Thuộc tính (mã:Nhãn, cách nhau bằng dấu phẩy)"><Input value={v.attrs} placeholder="deadline:Hạn chót, status:Trạng thái" onChange={(e) => setV({ ...v, attrs: e.target.value })} /></Field>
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
      { label: 'Xoá', danger: true, hidden: type.source !== 'custom', run: () => call('DELETE', url) },
    ]} />
  )
}

/** Tên loại bấm được → mở panel chi tiết đầy đủ (bảng chỉ hiện tóm tắt). */
export function TypeDetail({ type, actions }: { type: ResourceType; actions: string[] }) {
  const [open, setOpen] = useState(false)
  const list = (items: string[]) => items.length ? <span className="pills">{items.map((i) => <Pill key={i}>{i}</Pill>)}</span> : <span className="muted">—</span>
  return (
    <>
      <button type="button" className="link-cell" onClick={() => setOpen(true)}>
        <b>{type.name}</b>
        <span className="muted small">{type.code}</span>
      </button>
      {open && (
        <DetailDrawer title={type.name} onClose={() => setOpen(false)}>
          <dl className="kv">
            <dt>Mã</dt><dd>{type.code}</dd>
            <dt>Nguồn</dt><dd>{SOURCE_LABEL[type.source] ?? type.source}</dd>
            <dt>Đặc điểm</dt><dd>{type.is_container || type.archived_at ? <span className="pills">{type.is_container && <Pill>chứa con</Pill>}{type.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}</span> : <span className="muted">—</span>}</dd>
            <dt>Nằm trong</dt><dd>{type.allowed_parent_types ? list(type.allowed_parent_types) : <span className="muted">Đặt ở đâu cũng được</span>}</dd>
            <dt>Thuộc tính</dt><dd>{list((type.attr_schema ?? []).map((f) => (f.label && f.label !== f.key ? `${f.label} (${f.key})` : f.key)))}</dd>
            <dt>Quyền</dt><dd>{list(actions.map((a) => `${ACTION_VI[a] ?? a} (${type.code}:${a})`))}</dd>
          </dl>
        </DetailDrawer>
      )}
    </>
  )
}
