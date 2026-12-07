'use client'

import { KeyRound, Plus, UserCog, UserPlus } from 'lucide-react'
import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { AddButton, Avatar, Button, Card, Drawer, Empty, ErrorText, Field, Input, List, ListRow, Pill, RowActions, Switch, queryGate } from '@/components/ui'
import { HOME_PATH } from '@/config'
import { errorMessage, formatDateTime, parseForm } from '@/lib'
import { useAddManager, useApiKeys, useCreateKey, useDeleteApp, useManagers, useRemoveManager, useRevokeKey, useSetAppStatus } from '../hooks/use-apps'
import { apiKeySchema, managerSchema } from '../schemas'
import type { AppDetail } from '../types'

/** Xoá cứng app: bắt gõ lại mã app để không xoá nhầm. */
function DeleteAppDrawer({ code, onClose }: { code: string; onClose: () => void }) {
  const router = useRouter()
  const remove = useDeleteApp(code)
  const [typed, setTyped] = useState('')
  const submit = async () => {
    if (typed.trim() !== code) throw new Error(`Mã chưa khớp. Gõ đúng “${code}” để xác nhận.`)
    await remove.mutateAsync(typed.trim())
    router.push(HOME_PATH)
  }
  return (
    <Drawer title="Xoá ứng dụng" submitLabel="Xoá vĩnh viễn" onClose={onClose} onSubmit={submit}>
      <p className="hint">Xoá hẳn ứng dụng và <b>toàn bộ</b> dữ liệu: người dùng, tài nguyên, quyền, API key, nhật ký. Không khôi phục được. Muốn ngừng tạm thời thì tắt “Cho phép đăng nhập”.</p>
      <Field label={`Gõ mã ứng dụng “${code}” để xác nhận`}>
        <Input value={typed} onChange={(e) => setTyped(e.target.value)} autoComplete="off" spellCheck={false} required />
      </Field>
    </Drawer>
  )
}

function AppSettings({ code, app }: { code: string; app: AppDetail }) {
  const setStatus = useSetAppStatus(code)
  const [deleting, setDeleting] = useState(false)
  const error = errorMessage(setStatus.error)
  return (
    <Card>
      <div className="setting">
        <div><b>Mã ứng dụng</b><p>Đặt vào MAOX_APP_CODE của ứng dụng khách.</p></div>
        <Pill>{code}</Pill>
      </div>
      <div className="setting">
        <div><b>Cho phép đăng nhập</b><p>Tắt để tạm dừng ứng dụng, người dùng sẽ không đăng nhập được.</p></div>
        <Switch checked={app.status === 'active'} disabled={setStatus.isPending} onChange={(e) => setStatus.mutate(e.target.checked ? 'active' : 'paused')} aria-label="Cho phép đăng nhập" />
      </div>
      {app.can_delete && (
        <div className="setting">
          <div><b>Xoá ứng dụng</b><p>Xoá hẳn ứng dụng và toàn bộ dữ liệu; mã ứng dụng được dùng lại. Không khôi phục được.</p></div>
          <Button variant="danger" onClick={() => setDeleting(true)}>Xoá</Button>
        </div>
      )}
      <ErrorText error={error} />
      {deleting && <DeleteAppDrawer code={code} onClose={() => setDeleting(false)} />}
    </Card>
  )
}

const ROLE_LABEL: Record<string, string> = { tenant_owner: 'Chủ ứng dụng', app_manager: 'Người quản lý' }

/** Tài khoản Core cùng quản lý app: chủ (không gỡ được) và người quản lý (mời bằng email, gỡ được). */
function Managers({ code }: { code: string }) {
  const managers = useManagers(code)
  const add = useAddManager(code)
  const remove = useRemoveManager(code)
  const [open, setOpen] = useState(false)
  const [email, setEmail] = useState('')
  const wait = queryGate(managers)
  const submit = async () => {
    await add.mutateAsync(parseForm(managerSchema, { email }))
    setEmail('')
  }
  return (
    <>
      <div className="section-head">
        <h2>Người quản lý</h2>
        <AddButton label="Thêm người quản lý" Glyph={UserPlus} onClick={() => setOpen(true)} />
      </div>
      {wait ?? (!managers.data || managers.data.length === 0 ? <Empty>Chưa có ai.</Empty> : (
        <List>
          {managers.data.map((m) => (
            <ListRow key={m.id} leading={<Avatar icon={UserCog} />} title={m.name} sub={m.email}
              meta={<Pill tone={m.role === 'tenant_owner' ? 'green' : undefined}>{ROLE_LABEL[m.role] ?? m.role}</Pill>}
              actions={<RowActions title={m.name} actions={[{ label: 'Gỡ quyền quản lý', danger: true, hidden: !m.removable,
                confirm: `Gỡ quyền quản lý app của ${m.name} (${m.email})?`, run: () => remove.mutateAsync(m.id) }]} />} />
          ))}
        </List>
      ))}
      {open && (
        <Drawer title="Thêm người quản lý" submitLabel="Thêm" onClose={() => setOpen(false)} onSubmit={submit}>
          <p className="hint">Người quản lý xem và cấu hình được ứng dụng (người dùng, tài nguyên, quyền, API key) nhưng không xoá được ứng dụng và không thêm người quản lý khác. Người đó phải có tài khoản Web Core trước.</p>
          <Field label="Email tài khoản Web Core"><Input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required /></Field>
        </Drawer>
      )}
    </>
  )
}

function ApiKeys({ code }: { code: string }) {
  const keys = useApiKeys(code)
  const create = useCreateKey(code)
  const revoke = useRevokeKey(code)
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [fresh, setFresh] = useState('')
  const wait = queryGate(keys)
  const createKey = async () => {
    setFresh((await create.mutateAsync(parseForm(apiKeySchema, { name }))).key)
    setName('')
  }
  return (
    <>
      <div className="section-head">
        <h2>API key</h2>
        <AddButton label="Tạo key" Glyph={Plus} onClick={() => setOpen(true)} />
      </div>
      {fresh && <p className="secret" role="status">Key chỉ hiện một lần, hãy lưu ngay: {fresh}</p>}
      {wait ?? (!keys.data || keys.data.length === 0 ? <Empty>Chưa có API key.</Empty> : (
        <List>
          {keys.data.map((k) => (
            <ListRow key={k.id} leading={<Avatar icon={KeyRound} />} title={k.name}
              sub={`${k.key_prefix}… · dùng lần cuối: ${k.last_used_at ? formatDateTime(k.last_used_at) : '—'}`}
              meta={k.revoked_at && <Pill tone="red">Đã thu hồi</Pill>}
              actions={<RowActions title={k.name} actions={[{ label: 'Thu hồi', danger: true, hidden: !!k.revoked_at, confirm: `Thu hồi key "${k.name}"?`, run: () => revoke.mutateAsync(k.id) }]} />} />
          ))}
        </List>
      ))}
      {open && (
        <Drawer title="Tạo API key" onClose={() => setOpen(false)} onSubmit={createKey}>
          <Field label="Tên"><Input value={name} onChange={(e) => setName(e.target.value)} required /></Field>
        </Drawer>
      )}
    </>
  )
}

export function IntegrationTab({ code, app }: { code: string; app: AppDetail }) {
  return (
    <>
      <AppSettings code={code} app={app} />
      <ApiKeys code={code} />
      {app.can_share && <Managers code={code} />}
    </>
  )
}
