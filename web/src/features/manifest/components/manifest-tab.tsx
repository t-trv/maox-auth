'use client'

import { KeyRound, Layers, Shield } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { Avatar, Card, Empty, List, ListRow, Pill, queryGate } from '@/components/ui'
import { formatDateTime } from '@/lib'
import type { Tone } from '@/types'
import { useManifest } from '../hooks/use-manifest'
import type { ManifestResult } from '../types'

type Row = { key: string; title: string; sub: string }
const STATUS: [keyof ManifestResult, string, Tone][] = [
  ['created', 'Tạo mới', 'green'], ['updated', 'Cập nhật', 'gray'], ['skipped', 'Trùng, bỏ qua', 'amber'],
]
const GONE: [keyof ManifestResult, string, Tone][] = [
  ['archived', 'Ngừng dùng', 'amber'], ['removed', 'Đã xoá', 'red'], ['kept', 'Giữ lại (đang được gán)', 'amber'],
]

/** Manifest mới nhất app đã nộp: từng mục kèm kết quả (tạo mới / cập nhật / trùng nên bỏ qua), chỉ đọc. */
export function ManifestTab({ code }: { code: string }) {
  const manifest = useManifest(code)
  const wait = queryGate(manifest)
  if (wait || !manifest.data) return wait
  const { version, applied_at, body, result } = manifest.data
  if (!body || !result || version === null) return <Empty>Chưa nhận manifest nào. App khách gửi lên bằng PUT /service/manifest.</Empty>
  const tone = (key: string, table: typeof STATUS) => table.find(([k]) => result[k].includes(key))
  const groups: [string, LucideIcon, Row[]][] = [
    ['Loại tài nguyên', Layers, body.resource_types.map((t) => ({ key: `type:${t.code}`, title: t.name, sub: `${t.code}${t.parents?.length ? ` · thuộc ${t.parents.join(', ')}` : ''}` }))],
    ['Quyền', KeyRound, body.permissions.map((p) => ({ key: `permission:${p.type}:${p.action}`, title: p.name, sub: `${p.type}:${p.action}` }))],
    ['Vai trò', Shield, body.roles.map((r) => ({ key: `role:${r.code}`, title: r.name, sub: `${r.code} · ${r.permissions.length} quyền` }))],
  ]
  const gone = GONE.flatMap(([k, label, t]) => result[k].map((key) => ({ key, label, t })))
  return (
    <>
      <div className="stats">
        <div className="stat">Version<b>{version}</b></div>
        {STATUS.map(([k, label]) => <div key={k} className="stat">{label}<b>{result[k].length}</b></div>)}
      </div>
      <Card>
        <dl className="kv"><dt>Áp dụng lúc</dt><dd>{applied_at ? formatDateTime(applied_at) : '—'}</dd></dl>
      </Card>
      {groups.map(([label, icon, rows]) => rows.length > 0 && (
        <section key={label} className="stack">
          <h2 className="group-label">{label} <span>{rows.length}</span></h2>
          <List>
            {rows.map((r) => {
              const s = tone(r.key, STATUS)
              return <ListRow key={r.key} leading={<Avatar icon={icon} />} title={r.title} sub={r.sub} meta={s && <Pill tone={s[2]}>{s[1]}</Pill>} />
            })}
          </List>
        </section>
      ))}
      {gone.length > 0 && (
        <section className="stack">
          <h2 className="group-label">Không còn trong manifest <span>{gone.length}</span></h2>
          <List>{gone.map((g) => <ListRow key={g.key} title={g.key} meta={<Pill tone={g.t}>{g.label}</Pill>} />)}</List>
        </section>
      )}
    </>
  )
}
