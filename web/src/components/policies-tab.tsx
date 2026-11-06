import { Card, Empty, Pill } from '@/components/ui'
import { serverApi } from '@/server'
import type { Policy, Role } from '@/types'
import { AddPolicyButton, PolicyRowActions } from './policies-actions'

const conditionText = (p: Policy): string =>
  Object.values(p.condition ?? {}).flat().filter((r) => r !== null).map((r) => `${r.attr} ${r.op} ${r.value.join('–')}`).join(' · ') || 'không điều kiện'

export async function PoliciesTab({ code }: { code: string }) {
  const [policies, roles] = await Promise.all([serverApi<Policy[]>(`/apps/${code}/policies`), serverApi<Role[]>(`/apps/${code}/roles`)])
  return (
    <div className="stack">
      <div className="toolbar"><AddPolicyButton code={code} roles={roles.map((r) => r.code)} /></div>
      <p className="muted">Chính sách chỉ <b>thu hẹp</b> quyền. “Chặn”: điều kiện đúng thì cấm. “Chỉ cho phép khi”: quyền chỉ có hiệu lực lúc điều kiện đúng. Không điều kiện + chặn = cấm hẳn.</p>
      <Card flush>
        {policies.length === 0 ? <Empty>Chưa có chính sách.</Empty> : (
        <table className="table">
          <thead><tr><th>Tên</th><th>Kiểu</th><th>Điều kiện</th><th /></tr></thead>
          <tbody>
            {policies.map((p) => (
              <tr key={p.id}>
                <td data-label="Tên"><b>{p.name}</b> {p.role_code && <Pill>{p.role_code}</Pill>} {!p.enabled && <Pill tone="amber">Đã tắt</Pill>}</td>
                <td data-label="Kiểu"><Pill tone={p.effect === 'deny' ? 'red' : 'green'}>{p.effect === 'deny' ? 'Chặn' : 'Chỉ cho phép khi'}</Pill></td>
                <td data-label="Điều kiện" className="muted">{conditionText(p)}</td>
                <td className="actions"><PolicyRowActions code={code} policy={p} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        )}
      </Card>
    </div>
  )
}
