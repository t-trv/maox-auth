import { Card, Empty, Pill } from '@/components/ui'
import { serverApi } from '@/server'
import { ACTION_VI, SOURCE_LABEL } from '@/config'
import type { Permission, ResourceType } from '@/types'
import { AddTypeButton, TypeDetail, TypeRowActions } from './types-actions'

export async function TypesTab({ code }: { code: string }) {
  const [types, perms] = await Promise.all([serverApi<ResourceType[]>(`/apps/${code}/types`), serverApi<Permission[]>(`/apps/${code}/permissions`)])
  const ORDER = Object.keys(ACTION_VI)
  const actions = (t: string) => perms.filter((p) => p.code.startsWith(`${t}:`)).map((p) => p.code.slice(t.length + 1)).sort((a, b) => (ORDER.indexOf(a) + 1 || 9) - (ORDER.indexOf(b) + 1 || 9))
  const count = (n: number) => n ? n : <span className="muted">—</span>
  return (
    <div className="stack">
      <div className="toolbar"><AddTypeButton code={code} /></div>
      <Card flush>
        {types.length === 0 ? <Empty>Chưa có loại tài nguyên.</Empty> : (
        <table className="table">
          <thead><tr><th>Loại tài nguyên</th><th>Đặc điểm</th><th>Nguồn</th><th>Thuộc tính</th><th>Quyền</th><th /></tr></thead>
          <tbody>
            {types.map((t) => (
              <tr key={t.code}>
                <td data-label="Loại tài nguyên"><TypeDetail type={t} actions={actions(t.code)} /></td>
                <td data-label="Đặc điểm"><span className="pills">{t.is_container && <Pill>chứa con</Pill>}{t.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}{!t.is_container && !t.archived_at && <span className="muted">—</span>}</span></td>
                <td data-label="Nguồn" className="muted">{SOURCE_LABEL[t.source] ?? t.source}</td>
                <td data-label="Thuộc tính">{count((t.attr_schema ?? []).length)}</td>
                <td data-label="Quyền">{count(actions(t.code).length)}</td>
                <td className="actions"><TypeRowActions code={code} type={t} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        )}
      </Card>
    </div>
  )
}
