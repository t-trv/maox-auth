'use client'

import { Plus } from 'lucide-react'
import { useState } from 'react'
import { AddButton, Drawer, Field, Input, RowActions } from '@/components/ui'
import { parseForm } from '@/lib'
import { useAddRole, useDeleteRole } from '../hooks/use-rbac'
import { roleSchema } from '../schemas'
import type { Role } from '../types'

const EMPTY = { code: '', name: '', level: '0' }

export function AddRoleButton({ code }: { code: string }) {
  const [open, setOpen] = useState(false)
  const [v, setV] = useState(EMPTY)
  const add = useAddRole(code)
  return (
    <>
      <AddButton label="Thêm vai trò" Glyph={Plus} onClick={() => setOpen(true)} />
      {open && (
        <Drawer title="Thêm vai trò" onClose={() => setOpen(false)} onSubmit={async () => { await add.mutateAsync(parseForm(roleSchema, v)); setV(EMPTY) }}>
          <Field label="Mã vai trò"><Input value={v.code} pattern="[a-z][a-z0-9_]*" onChange={(e) => setV({ ...v, code: e.target.value })} required /></Field>
          <Field label="Tên vai trò"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
          <Field label="Cấp bậc (0–1000, càng lớn càng cao)"><Input value={v.level} inputMode="numeric" onChange={(e) => setV({ ...v, level: e.target.value })} required /></Field>
        </Drawer>
      )}
    </>
  )
}

/** Menu xoá cho vai trò tuỳ chỉnh */
export function RoleMenu({ code, role }: { code: string; role: Role }) {
  const remove = useDeleteRole(code)
  return <RowActions title={role.name} actions={[{ label: 'Xoá vai trò', danger: true, hidden: role.source !== 'custom', confirm: `Xoá vai trò "${role.name}"?`, run: () => remove.mutateAsync(role.code) }]} />
}
