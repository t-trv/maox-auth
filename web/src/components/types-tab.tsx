import { Card, Empty, Pill } from '@/components/ui'
import { serverApi } from '@/server'
import type { ResourceType } from '@/types'
import { AddTypeButton, TypeRowActions } from './types-actions'

export async function TypesTab({ code }: { code: string }) {
  const types = await serverApi<ResourceType[]>(`/apps/${code}/types`)
  return (
    <div className="stack">
      <div className="toolbar"><AddTypeButton code={code} /></div>
      <Card flush>
        {types.length === 0 ? <Empty>Chưa có loại tài nguyên.</Empty> : (
        <table className="table">
          <thead><tr><th>Mã</th><th>Tên</th><th>Nằm trong</th><th /></tr></thead>
          <tbody>
            {types.map((t) => (
              <tr key={t.code}>
                <td data-label="Mã" className="mono">{t.code}</td>
                <td data-label="Tên">{t.name} {t.is_container && <Pill>chứa con</Pill>} {t.source === 'builtin' && <Pill tone="green">mặc định</Pill>} {t.archived_at && <Pill tone="amber">Ngừng dùng</Pill>}</td>
                <td data-label="Nằm trong">{t.allowed_parent_types?.join(', ') ?? '—'}</td>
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
