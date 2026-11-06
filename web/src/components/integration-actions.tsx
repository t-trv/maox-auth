'use client'

import { Button, Card, Drawer, Empty, ErrorText, Field, Icon, Input, RowActions } from '@/components/ui'
import { call } from '@/api'
import { formatDateTime } from '@/utils'
import { useAction, useForm } from '@/hooks'
import { useRouter } from 'next/navigation'
import { useState } from 'react'
import type { ApiKey, ApiKeyCreated, AppDetail } from '@/types'

export function AppSettings({ code, app }: { code: string; app: AppDetail }) {
  const { error, act } = useAction()
  const router = useRouter()
  const patch = (json: object) => act(() => call('PATCH', `/apps/${code}`, json))
  const remove = () => act(async () => {
    if (!confirm(`Xoá ứng dụng "${app.name}"? Người dùng của ứng dụng sẽ không đăng nhập được nữa.`)) return
    await call('DELETE', `/apps/${code}`)
    router.push('/apps')
  })
  const active = app.status === 'active'
  return (
    <>
      <div className="setting">
        <div><b>Mã ứng dụng</b><p className="muted small">Đặt vào MAOX_APP_CODE của ứng dụng khách.</p></div>
        <span className="pill">{code}</span>
      </div>
      <div className="setting">
        <div><b>Cho phép đăng nhập</b><p className="muted small">Tắt để tạm dừng ứng dụng, người dùng sẽ không đăng nhập được.</p></div>
        <label className="switch"><input type="checkbox" checked={active} onChange={(e) => patch({ status: e.target.checked ? 'active' : 'paused' })} aria-label="Cho phép đăng nhập" /><span /></label>
      </div>
      <div className="setting">
        <div><b>Xoá ứng dụng</b><p className="muted small">Xoá vĩnh viễn ứng dụng cùng toàn bộ dữ liệu.</p></div>
        <Button variant="danger" onClick={remove}>Xoá ứng dụng</Button>
      </div>
      <ErrorText error={error} />
    </>
  )
}

export function ApiKeysCard({ code, keys }: { code: string; keys: ApiKey[] }) {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [fresh, setFresh] = useState('')
  const createKey = async () => {
    setFresh((await call<ApiKeyCreated>('POST', `/apps/${code}/keys`, { name })).key)
    setName('')
  }
  return (
    <Card flush>
      <div className="card-head">
        <h2>API key</h2>
        <Button onClick={() => setOpen(true)}><Icon name="plus" size={16} />Tạo key</Button>
      </div>
      {fresh && <p className="secret break">Key chỉ hiện một lần, hãy lưu ngay: {fresh}</p>}
      {keys.length === 0 ? <Empty>Chưa có API key.</Empty> : (
      <table className="table">
        <thead><tr><th>Key</th><th>Tên</th><th>Dùng lần cuối</th><th /></tr></thead>
        <tbody>
          {keys.map((k) => (
            <tr key={k.id}>
              <td data-label="Key" className="mono">{k.key_prefix}…</td>
              <td data-label="Tên">{k.name} {k.revoked_at && <span className="muted">(đã thu hồi)</span>}</td>
              <td data-label="Dùng lần cuối">{k.last_used_at ? formatDateTime(k.last_used_at) : '—'}</td>
              <td className="actions">
                <RowActions title={k.name} actions={[{ label: 'Thu hồi', danger: true, hidden: !!k.revoked_at, run: () => call('DELETE', `/apps/${code}/keys/${k.id}`) }]} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      )}
      {open && (
        <Drawer title="Tạo API key" onClose={() => setOpen(false)} onSubmit={createKey}>
          <Field label="Tên"><Input value={name} onChange={(e) => setName(e.target.value)} required /></Field>
        </Drawer>
      )}
    </Card>
  )
}
