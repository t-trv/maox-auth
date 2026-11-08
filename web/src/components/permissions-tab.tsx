import { Fragment } from 'react'
import { Card, Empty, UrlSearch } from '@/components/ui'
import { serverApi } from '@/server'
import type { Permission, ResourceType, Role } from '@/types'
import { AddRoleButtons, PermCheckbox, PermDetail } from './roles-actions'

export async function PermissionsTab({ code, q }: { code: string; q?: string }) {
  const [roles, all, types] = await Promise.all([serverApi<Role[]>(`/apps/${code}/roles`), serverApi<Permission[]>(`/apps/${code}/permissions`), serverApi<ResourceType[]>(`/apps/${code}/types`)])
  const typeName = (c: string) => types.find((t) => t.code === c)?.name ?? c
  const needle = q?.trim().toLowerCase()
  const perms = needle ? all.filter((p) => [p.name, p.code, p.description ?? ''].some((v) => v.toLowerCase().includes(needle))) : all
  const typeCode = (p: Permission) => p.code.split(':')[0]
  return (
    <div className="stack">
      <div className="toolbar between">
        <div className="toolbar-search"><UrlSearch placeholder="Tìm theo tên, mã hoặc mô tả" /></div>
        <AddRoleButtons code={code} only="perm" />
      </div>
      <Card flush>
        {perms.length === 0 ? <Empty>{all.length === 0 ? 'Chưa có quyền nào. Ứng dụng khách gửi manifest hoặc tạo quyền thủ công.' : 'Không có quyền nào khớp.'}</Empty> : (
        <div className="matrix-wrap">
          <table className="table matrix">
            <thead>
              <tr>
                <th>Quyền</th>
                {roles.map((r) => <th key={r.code} title={r.code}>{r.name}</th>)}
              </tr>
            </thead>
            <tbody>
              {perms.map((p, i) => (
                <Fragment key={p.code}>
                {(i === 0 || typeCode(perms[i - 1]) !== typeCode(p)) && (
                  <tr className="group-row"><td colSpan={roles.length + 1}><b>{typeName(typeCode(p))}</b> <span className="muted small">{typeCode(p)} · {perms.filter((x) => typeCode(x) === typeCode(p)).length} quyền</span></td></tr>
                )}
                <tr>
                  <td><PermDetail code={code} perm={p} typeName={typeName(typeCode(p))} roles={roles.filter((r) => r.permissions.includes(p.code) || r.code === 'admin').map((r) => r.name)} /></td>
                  {roles.map((r) => <td key={r.code} data-label={r.name}><PermCheckbox code={code} role={r} perm={p.code} /></td>)}
                </tr>
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
        )}
      </Card>
    </div>
  )
}
