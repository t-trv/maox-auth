'use client'

import { useState } from 'react'
import { Avatar, Button, DetailDrawer, Drawer, Empty, Field, Input, List, ListRow, Pill, RowActions, Select, queryGate } from '@/components/ui'
import { useRoles, type Role } from '@/features/rbac'
import { useAccess, useAddMember, useChangeMemberRole, useRemoveMember } from '../hooks/use-entities'
import type { AccessRow, TreeNode } from '../types'

function RoleSelect({ roles, value, onChange }: { roles: Role[]; value: string; onChange: (v: string) => void }) {
  return (
    <Field label="Vai trò">
      <Select value={value} onChange={(e) => onChange(e.target.value)} required>
        {roles.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
      </Select>
    </Field>
  )
}

/** Ô chọn ngày hết hạn của vai trò (không bắt buộc). Giá trị ngày dạng yyyy-mm-dd; hết hạn vào cuối ngày đó. */
function ExpiryField({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <Field label="Hết hạn vào ngày (không bắt buộc)">
      <Input type="date" value={value} min={new Date().toISOString().slice(0, 10)} onChange={(e) => onChange(e.target.value)} />
    </Field>
  )
}
const toIso = (d: string): string | null => (d ? new Date(`${d}T23:59:59`).toISOString() : null)
const toDate = (iso: string | null): string => (iso ? new Date(iso).toLocaleDateString('sv-SE') : '')

function AddMemberDrawer({ code, node, roles, onClose }: { code: string; node: TreeNode; roles: Role[]; onClose: () => void }) {
  const [email, setEmail] = useState('')
  const [role, setRole] = useState(roles[0]?.code ?? '')
  const [until, setUntil] = useState('')
  const add = useAddMember(code, node.id)
  return (
    <Drawer title={`Gán vai trò trên ${node.name}`} submitLabel="Gán" onClose={onClose} onSubmit={() => add.mutateAsync({ email: email.trim(), role_code: role, expires_at: toIso(until) })}>
      <Field label="Email"><Input type="email" value={email} onChange={(e) => setEmail(e.target.value)} inputMode="email" autoCapitalize="none" required autoFocus /></Field>
      <RoleSelect roles={roles} value={role} onChange={setRole} />
      <ExpiryField value={until} onChange={setUntil} />
      <p className="hint">Email chưa có tài khoản sẽ nhận lời mời 14 ngày, tự gán khi họ đăng ký hoặc đăng nhập (ngày hết hạn chỉ áp cho người đã có tài khoản).</p>
    </Drawer>
  )
}

function ChangeRoleDrawer({ code, node, row, roles, onClose }: { code: string; node: TreeNode; row: AccessRow; roles: Role[]; onClose: () => void }) {
  const [role, setRole] = useState(row.role_code)
  const [until, setUntil] = useState(toDate(row.expires_at))
  const change = useChangeMemberRole(code, node.id)
  return (
    <Drawer title={`Vai trò của ${row.who ?? ''}`} submitLabel="Lưu" onClose={onClose} onSubmit={() => change.mutateAsync({ memberId: row.id, role_code: role, expires_at: toIso(until) })}>
      <RoleSelect roles={roles} value={role} onChange={setRole} />
      {row.kind === 'member' && <ExpiryField value={until} onChange={setUntil} />}
    </Drawer>
  )
}

function AccessRowItem({ code, node, row, roles }: { code: string; node: TreeNode; row: AccessRow; roles: Role[] }) {
  const [editing, setEditing] = useState(false)
  const remove = useRemoveMember(code, node.id)
  const who = row.who ?? ''
  const from = row.inherited ? `Kế thừa từ ${row.source_name ?? 'toàn ứng dụng'}` : 'Gán trực tiếp'
  return (
    <>
      <ListRow leading={<Avatar name={who} />} title={who} sub={`${row.role_name} · ${from}${row.expires_at ? ` · hết hạn ${new Date(row.expires_at).toLocaleDateString('vi-VN')}` : ''}`}
        meta={(row.is_owner || row.kind === 'invitation') && <>{row.is_owner && <Pill>Chủ sở hữu</Pill>}{row.kind === 'invitation' && <Pill tone="amber">Chờ đăng ký</Pill>}</>}
        actions={!row.inherited && (
          <RowActions title={who} actions={[
            { label: 'Đổi vai trò', run: () => setEditing(true) },
            { label: 'Gỡ quyền', danger: true, confirm: `Gỡ ${who} khỏi “${node.name}”?`, run: () => remove.mutateAsync(row.id) },
          ]} />
        )} />
      {editing && <ChangeRoleDrawer code={code} node={node} row={row} roles={roles} onClose={() => setEditing(false)} />}
    </>
  )
}

/** Ai đang có quyền trên một nút (trực tiếp, kế thừa, lời mời) và gán / đổi / gỡ vai trò cho từng người. */
export function AccessDrawer({ code, node, onClose }: { code: string; node: TreeNode; onClose: () => void }) {
  const access = useAccess(code, node.id)
  const roles = useRoles(code)
  const [adding, setAdding] = useState(false)
  const wait = queryGate(access, roles)
  return (
    <DetailDrawer title={node.name} onClose={onClose}>
      {wait ?? (access.data && roles.data && (
        <>
          <Button onClick={() => setAdding(true)} block>Gán vai trò cho người dùng</Button>
          {access.data.length === 0 ? <Empty>Chưa ai có quyền trên nút này.</Empty> : (
            <List>{access.data.map((r) => <AccessRowItem key={`${r.kind}-${r.id}`} code={code} node={node} row={r} roles={roles.data} />)}</List>
          )}
          {adding && <AddMemberDrawer code={code} node={node} roles={roles.data} onClose={() => setAdding(false)} />}
        </>
      ))}
    </DetailDrawer>
  )
}
