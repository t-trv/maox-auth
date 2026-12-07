'use client'

import { useState } from 'react'
import { DataTable, Empty, Pill, queryGate, type Column } from '@/components/ui'
import { ACTION_VI, SOURCE_LABEL } from '@/config'
import { usePermissions, useResourceTypes } from '../hooks/use-rbac'
import type { ResourceType } from '../types'
import { AddTypeButton, TypeDetail, TypeRowActions } from './type-actions'

const ORDER = Object.keys(ACTION_VI)

export function TypesTab({ code }: { code: string }) {
  const types = useResourceTypes(code)
  const [open, setOpen] = useState<ResourceType | null>(null)
  const perms = usePermissions(code)
  const wait = queryGate(types, perms)
  if (wait || !types.data || !perms.data) return wait
  const actions = (t: string) => perms.data.filter((p) => p.code.startsWith(`${t}:`)).map((p) => p.code.slice(t.length + 1))
    .sort((a, b) => (ORDER.indexOf(a) + 1 || 9) - (ORDER.indexOf(b) + 1 || 9))
  const columns: Column<ResourceType>[] = [
    { key: 'name', label: 'Loại', render: (t) => <>{t.name}<small>{t.code}</small></> },
    { key: 'source', label: 'Nguồn', render: (t) => SOURCE_LABEL[t.source] ?? t.source },
    { key: 'attrs', label: 'Thuộc tính', render: (t) => `${t.attr_schema.length}` },
    { key: 'perms', label: 'Quyền', render: (t) => `${actions(t.code).length}` },
    { key: 'state', label: 'Trạng thái', render: (t) => <>{t.is_container && <Pill>chứa con</Pill>}{t.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}</> },
  ]
  return (
    <>
      <div className="toolbar"><AddTypeButton code={code} /></div>
      {types.data.length === 0 ? <Empty>Chưa có loại tài nguyên.</Empty> : (
        <DataTable columns={columns} rows={types.data} rowKey={(t) => t.code} onRowClick={setOpen} actions={(t) => <TypeRowActions code={code} type={t} />} />
      )}
      {open && <TypeDetail type={open} actions={actions(open.code)} onClose={() => setOpen(null)} />}
    </>
  )
}
