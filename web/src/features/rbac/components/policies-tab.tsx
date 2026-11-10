'use client'

import { ScrollText } from 'lucide-react'
import { Avatar, Empty, List, ListRow, Pill, queryGate } from '@/components/ui'
import { usePolicies, useRoles } from '../hooks/use-rbac'
import type { Policy } from '../types'
import { AddPolicyButton, PolicyRowActions } from './policy-actions'

const conditionText = (p: Policy): string =>
  [...(p.condition?.all ?? []), ...(p.condition?.any ?? [])].map((r) => `${r.attr} ${r.op} ${r.value.join('–')}`).join(' · ') || 'không điều kiện'

export function PoliciesTab({ code }: { code: string }) {
  const policies = usePolicies(code)
  const roles = useRoles(code)
  const wait = queryGate(policies, roles)
  if (wait || !policies.data || !roles.data) return wait
  return (
    <>
      <div className="toolbar"><AddPolicyButton code={code} roles={roles.data.map((r) => r.code)} /></div>
      <p className="hint">Chính sách chỉ <b>thu hẹp</b> quyền. “Chặn”: điều kiện đúng thì cấm. “Chỉ cho phép khi”: quyền chỉ có hiệu lực lúc điều kiện đúng. Không điều kiện + chặn = cấm hẳn.</p>
      {policies.data.length === 0 ? <Empty>Chưa có chính sách.</Empty> : (
        <List>
          {policies.data.map((p) => (
            <ListRow key={p.id} leading={<Avatar icon={ScrollText} />} title={p.name} sub={`${p.role_code ? `${p.role_code} · ` : ''}${conditionText(p)}`}
              meta={<><Pill tone={p.effect === 'deny' ? 'red' : 'green'}>{p.effect === 'deny' ? 'Chặn' : 'Chỉ cho phép khi'}</Pill>{!p.enabled && <Pill tone="amber">Đã tắt</Pill>}</>}
              actions={<PolicyRowActions code={code} policy={p} />} />
          ))}
        </List>
      )}
    </>
  )
}
