'use client'

import { DataTable, Empty, Pill, queryGate, type Column } from '@/components/ui'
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
  const columns: Column<Policy>[] = [
    { key: 'name', label: 'Chính sách', render: (p) => <>{p.name}<small>{p.role_code ? `${p.role_code} · ` : ''}{conditionText(p)}</small></> },
    { key: 'effect', label: 'Kiểu', render: (p) => <>{p.effect === 'deny' ? <Pill tone="red">Chặn</Pill> : <Pill tone="green">Chỉ cho phép khi</Pill>}{!p.enabled && <Pill tone="amber">Đã tắt</Pill>}</> },
  ]
  return (
    <>
      <div className="toolbar"><AddPolicyButton code={code} roles={roles.data.map((r) => r.code)} /></div>
      <p className="hint">Chính sách chỉ <b>thu hẹp</b> quyền. “Chặn”: điều kiện đúng thì cấm. “Chỉ cho phép khi”: quyền chỉ có hiệu lực lúc điều kiện đúng. Không điều kiện + chặn = cấm hẳn.</p>
      {policies.data.length === 0 ? <Empty>Chưa có chính sách.</Empty> : (
        <DataTable columns={columns} rows={policies.data} rowKey={(p) => p.id} actions={(p) => <PolicyRowActions code={code} policy={p} />} />
      )}
    </>
  )
}
