import { Card, Empty } from '@/components/ui'
import { serverApi } from '@/server'
import type { Permission, Role } from '@/types'
import { AddRoleButtons, PermCheckbox, PermLabel, RoleHead } from './roles-actions'

export async function RolesTab({ code }: { code: string }) {
  const [roles, perms] = await Promise.all([serverApi<Role[]>(`/apps/${code}/roles`), serverApi<Permission[]>(`/apps/${code}/permissions`)])
  return (
    <div className="stack">
      <div className="toolbar"><AddRoleButtons code={code} /></div>
      <div className="role-chips">{roles.map((r) => <span key={r.code} className="pill"><RoleHead code={code} role={r} /></span>)}</div>
      <Card flush>
        {perms.length === 0 ? <Empty>Chưa có quyền nào. Ứng dụng khách gửi manifest hoặc tạo quyền thủ công.</Empty> : (
        <div className="matrix-wrap">
          <table className="table matrix">
            <thead>
              <tr>
                <th>Quyền</th>
                {roles.map((r) => <th key={r.code}><RoleHead code={code} role={r} /></th>)}
              </tr>
            </thead>
            <tbody>
              {perms.map((p) => (
                <tr key={p.code}>
                  <td><PermLabel code={code} perm={p} /></td>
                  {roles.map((r) => <td key={r.code} data-label={r.code}><PermCheckbox code={code} role={r} perm={p.code} /></td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        )}
      </Card>
    </div>
  )
}
