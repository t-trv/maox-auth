'use client'

import { KeyRound, Layers, Shield } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { Avatar, Card, Empty, List, ListRow, Loading, Pill, StatsSkeleton, queryGateAs } from '@/components/ui'
import { formatDateTime } from '@/lib'
import type { Tone } from '@/types'
import { useManifest, useManifestHistory } from '../hooks/use-manifest'
import type { ManifestResult } from '../types'

type Row = { key: string; title: string; sub: string }
const STATUS: [keyof ManifestResult, string, Tone][] = [
  ['created', 'Tạo mới', 'green'], ['updated', 'Cập nhật', 'gray'], ['skipped', 'Trùng, bỏ qua', 'amber'],
]
const GONE: [keyof ManifestResult, string, Tone][] = [
  ['archived', 'Ngừng dùng', 'amber'], ['removed', 'Đã xoá', 'red'], ['kept', 'Giữ lại (đang được gán)', 'amber'],
]

/** Các bản manifest đã áp dụng, mới nhất trước: version, lúc áp dụng, số mục tạo / cập nhật / xoá. */
function History({ code }: { code: string }) {
  const history = useManifestHistory(code)
  if (!history.data || history.data.length < 2) return null
  const n = (r: ManifestResult, ...k: (keyof ManifestResult)[]) => k.reduce((s, x) => s + r[x].length, 0)
  return (
    <section className="stack">
      <h2 className="group-label">Lịch sử <span>{history.data.length}</span></h2>
      <List>
        {history.data.map((h) => (
          <ListRow key={h.version} title={`Version ${h.version}`} sub={`${formatDateTime(h.applied_at)} · tạo ${n(h.result, 'created')} · cập nhật ${n(h.result, 'updated')} · bỏ ${n(h.result, 'archived', 'removed')}`} />
        ))}
      </List>
    </section>
  )
}

/** Manifest mới nhất app đã nộp: từng mục kèm kết quả (tạo mới / cập nhật / trùng nên bỏ qua), chỉ đọc. */
export function ManifestTab({ code }: { code: string }) {
  const manifest = useManifest(code)
  const wait = queryGateAs(<><StatsSkeleton /><Loading rows={3} /></>, manifest)
  if (wait || !manifest.data) return wait
  const { version, applied_at, body, result } = manifest.data
  if (!body || !result || version === null) return <Empty>Chưa nhận manifest nào. App khách gửi lên bằng PUT /service/manifest.</Empty>
  const tone = (key: string, table: typeof STATUS) => table.find(([k]) => result[k].includes(key))
  const groups: [string, LucideIcon, Row[]][] = [
    ['Loại tài nguyên', Layers, body.resource_types.map((t) => ({ key: `type:${t.code}`, title: t.name, sub: `${t.code}${t.parents?.length ? ` · thuộc ${t.parents.join(', ')}` : ''}` }))],
    ['Quyền', KeyRound, body.permissions.map((p) => ({ key: `permission:${p.type}:${p.action}`, title: p.name, sub: `${p.type}:${p.action}` }))],
    ['Vai trò', Shield, body.roles.map((r) => ({ key: `role:${r.code}`, title: r.name, sub: `${r.code} · cấp ${r.level} · ${r.permissions.length} quyền` }))],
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
      <History code={code} />
      {gone.length > 0 && (
        <section className="stack">
          <h2 className="group-label">Không còn trong manifest <span>{gone.length}</span></h2>
          <List>{gone.map((g) => <ListRow key={g.key} title={g.key} meta={<Pill tone={g.t}>{g.label}</Pill>} />)}</List>
        </section>
      )}
    </>
  )
}
