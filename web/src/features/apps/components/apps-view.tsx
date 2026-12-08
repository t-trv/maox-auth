'use client'

import Link from 'next/link'
import { useState } from 'react'
import { PageHeader } from '@/components'
import { BarList, BarsSkeleton, ChartSkeleton, ColumnChart, Empty, StatsSkeleton, queryGateAs } from '@/components/ui'
import { NEW_APP_HREF } from '@/config'
import { useOverview } from '../hooks/use-apps'
import { CreateAppDrawer } from './create-app-drawer'

export const RANGES = [7, 30, 90] as const
/** '2026-12-06' -> '06/12' (ngày đã tính theo giờ Việt Nam ở API). */
export const dayLabel = (d: string) => `${d.slice(8, 10)}/${d.slice(5, 7)}`

/** Trang chủ Web Core: số liệu gộp các app mình quản lý, đồ thị theo ngày, danh sách app. */
export function AppsView({ creating }: { creating: boolean }) {
  const [days, setDays] = useState<number>(30)
  const data = useOverview(days)
  const wait = queryGateAs(<><StatsSkeleton sub={[3]} /><div className="dash-grid"><ChartSkeleton /><ChartSkeleton /><BarsSkeleton /><BarsSkeleton /></div></>, data)
  const o = data.data
  const sum = (k: 'signups' | 'logins') => (o?.daily ?? []).reduce((n, d) => n + d[k], 0)
  return (
    <>
      <PageHeader title="Tổng quan" />
      {o?.apps !== 0 && (
        <div className="dash-head">
          <div className="chips" role="group" aria-label="Khoảng thời gian">
            {RANGES.map((r) => (
              <button key={r} type="button" className={`chip ${r === days ? 'active' : ''}`} aria-pressed={r === days} onClick={() => setDays(r)}>{r} ngày</button>
            ))}
          </div>
        </div>
      )}
      {wait ?? (!o ? null : o.apps === 0 ? (
        <Empty>Chưa có ứng dụng. <Link href={NEW_APP_HREF}><b>Tạo ứng dụng đầu tiên</b></Link> để lấy mã và API key.</Empty>
      ) : (
        <>
          <div className="stats">
            <div className="stat">Ứng dụng<b>{o.apps}</b>{o.paused_apps > 0 && <small>{o.paused_apps} đang tạm dừng</small>}</div>
            <div className="stat">Người dùng<b>{o.users}</b>{o.locked > 0 && <small>{o.locked} bị khoá</small>}</div>
            <div className="stat">Tài nguyên<b>{o.entities}</b></div>
            <div className="stat">Đăng ký mới<b>{o.new_users}</b><small>trong {days} ngày</small></div>
          </div>
          <div className="dash-grid">
            <ColumnChart title="Người dùng mới mỗi ngày" sub={`${sum('signups')} người trong ${days} ngày`} unit=" người"
              points={o.daily.map((d) => ({ key: d.day, label: dayLabel(d.day), value: d.signups }))} />
            <ColumnChart title="Lượt đăng nhập mỗi ngày" sub={`${sum('logins')} lượt trong ${days} ngày`} unit=" lượt"
              points={o.daily.map((d) => ({ key: d.day, label: dayLabel(d.day), value: d.logins }))} />
            <BarList title="Người dùng theo ứng dụng" sub={`Tổng ${o.users} người`}
              rows={o.by_app.map((a) => ({ key: a.code, label: a.name, value: a.users, href: `/apps/${a.code}/users` }))} />
            <BarList title={`Người dùng mới theo ứng dụng`} sub={`Trong ${days} ngày`}
              rows={[...o.by_app].sort((a, b) => b.new_users - a.new_users).map((a) => ({ key: a.code, label: a.name, value: a.new_users, href: `/apps/${a.code}/users` }))} />
          </div>
        </>
      ))}
      {creating && <CreateAppDrawer />}
    </>
  )
}
