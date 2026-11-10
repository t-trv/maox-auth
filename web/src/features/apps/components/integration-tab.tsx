'use client'

import { KeyRound, Plus } from 'lucide-react'
import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { AddButton, Avatar, Button, Card, Drawer, Empty, ErrorText, Field, Input, List, ListRow, Pill, RowActions, Switch, queryGate } from '@/components/ui'
import { HOME_PATH } from '@/config'
import { errorMessage, formatDateTime, parseForm } from '@/lib'
import { useApiKeys, useCreateKey, useDeleteApp, useRevokeKey, useSetAppStatus } from '../hooks/use-apps'
import { apiKeySchema } from '../schemas'
import type { AppDetail } from '../types'

function AppSettings({ code, app }: { code: string; app: AppDetail }) {
  const router = useRouter()
  const setStatus = useSetAppStatus(code)
  const remove = useDeleteApp(code)
  const error = errorMessage(setStatus.error ?? remove.error)
  const onDelete = async () => {
    if (!confirm(`Xoá ứng dụng "${app.name}"? Người dùng của ứng dụng sẽ không đăng nhập được nữa.`)) return
    await remove.mutateAsync()
    router.push(HOME_PATH)
  }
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
      <div className="setting">
        <div><b>Xoá ứng dụng</b><p>Ẩn ứng dụng khỏi danh sách; người dùng không đăng nhập được nữa (xoá mềm).</p></div>
        <Button variant="danger" onClick={() => void onDelete().catch(() => undefined)}>Xoá</Button>
      </div>
      <ErrorText error={error} />
    </Card>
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
    </>
  )
}
