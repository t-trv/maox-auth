'use client'

import { Layers } from 'lucide-react'
import { useState } from 'react'
import { Avatar, Empty, List, ListRow, Pill, queryGate } from '@/components/ui'
import { ACTION_VI, SOURCE_LABEL } from '@/config'
import { usePermissions, useResourceTypes } from '../hooks/use-rbac'
import type { ResourceType } from '../types'
import { AddTypeButton, TypeDetail, TypeRowActions } from './type-actions'

const ORDER = Object.keys(ACTION_VI)

/** Một loại tài nguyên: bấm dòng để xem chi tiết; hành động phụ ở nút ⋮. */
function TypeRow({ code, type, actions }: { code: string; type: ResourceType; actions: string[] }) {
  const [open, setOpen] = useState(false)
  return (
    <>
      <ListRow leading={<Avatar icon={Layers} />} title={type.name} sub={`${type.code} · ${SOURCE_LABEL[type.source] ?? type.source} · ${type.attr_schema.length} thuộc tính · ${actions.length} quyền`}
        meta={<>{type.is_container && <Pill>chứa con</Pill>}{type.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}</>}
        onClick={() => setOpen(true)} actions={<TypeRowActions code={code} type={type} />} />
      {open && <TypeDetail type={type} actions={actions} onClose={() => setOpen(false)} />}
    </>
  )
}

export function TypesTab({ code }: { code: string }) {
  const types = useResourceTypes(code)
  const perms = usePermissions(code)
  const wait = queryGate(types, perms)
  if (wait || !types.data || !perms.data) return wait
  const actions = (t: string) => perms.data.filter((p) => p.code.startsWith(`${t}:`)).map((p) => p.code.slice(t.length + 1))
    .sort((a, b) => (ORDER.indexOf(a) + 1 || 9) - (ORDER.indexOf(b) + 1 || 9))
  return (
    <>
      <div className="toolbar"><AddTypeButton code={code} /></div>
      {types.data.length === 0 ? <Empty>Chưa có loại tài nguyên.</Empty> : (
        <List>{types.data.map((t) => <TypeRow key={t.code} code={code} type={t} actions={actions(t.code)} />)}</List>
      )}
    </>
  )
}
