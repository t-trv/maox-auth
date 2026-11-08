import { Card, Empty } from '@/components/ui'
import { serverApi } from '@/server'
import { SOURCE_LABEL } from '@/config'
import type { Role } from '@/types'
import { AddRoleButtons, RoleMenu } from './roles-actions'

export async function RolesTab({ code }: { code: string }) {
  const roles = await serverApi<Role[]>(`/apps/${code}/roles`)
  return (
    <div className="stack">
      <div className="toolbar"><AddRoleButtons code={code} only="role" /></div>
      <Card flush>
        {roles.length === 0 ? <Empty>Chưa có vai trò nào.</Empty> : (
        <table className="table">
          <thead><tr><th>Vai trò</th><th>Mã</th><th>Nguồn</th><th>Số quyền</th><th className="actions" /></tr></thead>
          <tbody>
            {roles.map((r) => (
              <tr key={r.code}>
                <td data-label="Vai trò"><b>{r.name}</b></td>
                <td data-label="Mã">{r.code}</td>
                <td data-label="Nguồn" className="muted">{SOURCE_LABEL[r.source] ?? r.source}</td>
                <td data-label="Số quyền">{r.permissions.length}</td>
                <td className="actions"><RoleMenu code={code} role={r} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        )}
      </Card>
    </div>
  )
}
