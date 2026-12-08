'use client'

import Link from 'next/link'
import { useState } from 'react'
import { Card, ChartSkeleton, ColumnChart, StatsSkeleton, queryGateAs } from '@/components/ui'
import { usePermissions, useRoles } from '@/features/rbac'
import { formatDateTime } from '@/lib'
import { useAppStats } from '../hooks/use-apps'
import type { AppDetail } from '../types'
import { RANGES, dayLabel } from './apps-view'

const ChartsSkeleton = () => <div className="dash-grid"><ChartSkeleton /><ChartSkeleton /></div>

/** Khung chờ của cả tab (khi trang app còn đang tải thông tin app). */
export const OverviewSkeleton = () => <><StatsSkeleton /><div className="dash-head" aria-hidden><div className="chips"><span className="chip">&nbsp;</span></div></div><ChartsSkeleton /></>

export function OverviewTab({ code, app }: { code: string; app: AppDetail }) {
  const roles = useRoles(code)
  const perms = usePermissions(code)
  const [days, setDays] = useState<number>(30)
  const chart = useAppStats(code, days)
  const daily = chart.data?.daily ?? []
  const sum = (k: 'logins' | 'entities') => daily.reduce((n, d) => n + d[k], 0)
  const stats = [
    ['users', 'Người dùng', app.users],
    ['resources', 'Tài nguyên', app.entities],
    ['access', 'Vai trò', roles.data?.length],
    ['access', 'Quyền', perms.data?.length],
  ] as const
  return (
    <>
      {queryGateAs(<StatsSkeleton />, roles, perms) ?? (
        <div className="stats">
          {stats.map(([tab, label, n]) => (
            <Link key={label} href={`/apps/${code}/${tab}`} className="stat">
              {label}
              <b>{n}</b>
            </Link>
          ))}
        </div>
      )}
      <div className="dash-head">
        <div className="chips" role="group" aria-label="Khoảng thời gian">
          {RANGES.map((r) => (
            <button key={r} type="button" className={`chip ${r === days ? 'active' : ''}`} aria-pressed={r === days} onClick={() => setDays(r)}>{r} ngày</button>
          ))}
        </div>
      </div>
      {queryGateAs(<ChartsSkeleton />, chart) ?? (
        <div className="dash-grid">
          <ColumnChart title="Lượt đăng nhập mỗi ngày" sub={`${sum('logins')} lượt trong ${days} ngày`} unit=" lượt"
            points={daily.map((d) => ({ key: d.day, label: dayLabel(d.day), value: d.logins }))} />
          <ColumnChart title="Tài nguyên tạo mới mỗi ngày" sub={`${sum('entities')} tài nguyên trong ${days} ngày`} unit=" tài nguyên"
            points={daily.map((d) => ({ key: d.day, label: dayLabel(d.day), value: d.entities }))} />
        </div>
      )}
      <Card>
        <dl className="kv">
          <dt>Mã ứng dụng</dt><dd>{app.code}</dd>
          {app.description && <><dt>Mô tả</dt><dd>{app.description}</dd></>}
          <dt>Tạo lúc</dt><dd>{formatDateTime(app.created_at)}</dd>
        </dl>
      </Card>
    </>
  )
}
