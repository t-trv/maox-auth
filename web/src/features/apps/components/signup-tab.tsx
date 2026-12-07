'use client'

import { Mail, Plus } from 'lucide-react'
import { useState } from 'react'
import { AddButton, Avatar, Card, Drawer, Empty, ErrorText, Field, Input, List, ListRow, RowActions, Select, queryGate } from '@/components/ui'
import { useRoles } from '@/features/rbac'
import { errorMessage, formatDate, parseForm } from '@/lib'
import { useCreateInvitation, useDeleteInvitation, useInvitations, useSetSignup } from '../hooks/use-apps'
import { inviteSchema } from '../schemas'
import type { AppDetail, SignupMode } from '../types'

const MODES: [SignupMode, string, string][] = [
  ['public', 'Công khai', 'Ai cũng tự đăng ký được.'],
  ['invite', 'Theo lời mời', 'Chỉ email đã được mời (hiệu lực 7 ngày) mới đăng ký được.'],
  ['closed', 'Đóng', 'Không ai tự đăng ký được. Người dùng chỉ do ứng dụng tạo.'],
]
const NO_ROLE = ''

function SignupSettings({ code, app }: { code: string; app: AppDetail }) {
  const roles = useRoles(code)
  const save = useSetSignup(code)
  const wait = queryGate(roles)
  if (wait || !roles.data) return wait
  const mode = app.signup_mode as SignupMode
  return (
    <Card>
      <div className="setting setting-stack">
        <div><b>Chế độ đăng ký</b><p>{MODES.find(([m]) => m === mode)?.[2]}</p></div>
        <Select aria-label="Chế độ đăng ký" value={mode} disabled={save.isPending} onChange={(e) => save.mutate({ signup_mode: e.target.value as SignupMode })}>
          {MODES.map(([m, label]) => <option key={m} value={m}>{label}</option>)}
        </Select>
      </div>
      <div className="setting setting-stack">
        <div><b>Vai trò mặc định</b><p>Gán cho người tự đăng ký sau khi xác minh email. Người được mời nhận vai trò ghi trong lời mời.</p></div>
        <Select aria-label="Vai trò mặc định" value={app.default_role ?? NO_ROLE} disabled={save.isPending}
          onChange={(e) => save.mutate({ default_role: e.target.value || null })}>
          <option value={NO_ROLE}>Không gán vai trò</option>
          {roles.data.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
        </Select>
      </div>
      <ErrorText error={errorMessage(save.error)} />
    </Card>
  )
}

function Invitations({ code, mode }: { code: string; mode: SignupMode }) {
  const invites = useInvitations(code)
  const roles = useRoles(code)
  const create = useCreateInvitation(code)
  const remove = useDeleteInvitation(code)
  const [open, setOpen] = useState(false)
  const [email, setEmail] = useState('')
  const [role, setRole] = useState('')
  const wait = queryGate(invites, roles)
  const submit = async () => {
    await create.mutateAsync(parseForm(inviteSchema, { email, role }))
    setEmail('')
  }
  return (
    <>
      <div className="section-head">
        <h2>Lời mời đăng ký</h2>
        <AddButton label="Mời" Glyph={Plus} onClick={() => { setRole(roles.data?.[0]?.code ?? ''); setOpen(true) }} />
      </div>
      {mode !== 'invite' && <p className="hint">Lời mời chỉ có tác dụng khi chế độ đăng ký là “Theo lời mời”.</p>}
      {wait ?? (!invites.data || invites.data.length === 0 ? <Empty>Chưa có lời mời nào còn hiệu lực.</Empty> : (
        <List>
          {invites.data.map((i) => (
            <ListRow key={i.id} leading={<Avatar icon={Mail} />} title={i.email}
              sub={`Vai trò: ${roles.data?.find((r) => r.code === i.role)?.name ?? i.role} · hết hạn ${formatDate(i.expires_at)}`}
              actions={<RowActions title={i.email} actions={[{ label: 'Thu hồi lời mời', danger: true, confirm: `Thu hồi lời mời của ${i.email}?`, run: () => remove.mutateAsync(i.id) }]} />} />
          ))}
        </List>
      ))}
      {open && (
        <Drawer title="Mời đăng ký" submitLabel="Mời" onClose={() => setOpen(false)} onSubmit={submit}>
          <Field label="Email"><Input type="email" inputMode="email" autoComplete="off" value={email} onChange={(e) => setEmail(e.target.value)} required /></Field>
          <Field label="Vai trò">
            <Select value={role} onChange={(e) => setRole(e.target.value)} required>
              {roles.data?.map((r) => <option key={r.code} value={r.code}>{r.name}</option>)}
            </Select>
          </Field>
        </Drawer>
      )}
    </>
  )
}

export function SignupTab({ code, app }: { code: string; app: AppDetail }) {
  return (
    <>
      <SignupSettings code={code} app={app} />
      <Invitations code={code} mode={app.signup_mode as SignupMode} />
    </>
  )
}
