'use client'

import { Plus } from 'lucide-react'
import Link from 'next/link'
import { useState } from 'react'
import { PageHeader } from '@/components'
import { AddButton, Avatar, BarList, ColumnChart, Empty, List, ListRow, Pill, UrlSearch, queryGate } from '@/components/ui'
import { NEW_APP_HREF } from '@/config'
import { useOverview } from '../hooks/use-apps'
import { CreateAppDrawer } from './create-app-drawer'

const RANGES = [7, 30, 90] as const
/** '2026-12-06' -> '06/12' (ngày đã tính theo giờ Việt Nam ở API). */
const dayLabel = (d: string) => `${d.slice(8, 10)}/${d.slice(5, 7)}`

/** Trang chủ Web Core: số liệu gộp các app mình quản lý, đồ thị theo ngày, danh sách app. */
export function AppsView({ creating, q }: { creating: boolean; q: string }) {
  const [days, setDays] = useState<number>(30)
  const data = useOverview(days)
  const wait = queryGate(data)
  const o = data.data
  const needle = q.trim().toLowerCase()
  const shown = (o?.by_app ?? []).filter((a) => (a.name + a.code).toLowerCase().includes(needle))
  const sum = (k: 'signups' | 'logins') => (o?.daily ?? []).reduce((n, d) => n + d[k], 0)
  return (
    <>
      <PageHeader title="Tổng quan" actions={<AddButton label="Tạo ứng dụng" href={NEW_APP_HREF} Glyph={Plus} />} />
      {wait ?? (!o ? null : o.apps === 0 ? (
        <Empty>Chưa có ứng dụng. <Link href={NEW_APP_HREF}><b>Tạo ứng dụng đầu tiên</b></Link> để lấy mã và API key.</Empty>
      ) : (
        <>
          <div className="dash-head">
            <div className="chips" role="group" aria-label="Khoảng thời gian">
              {RANGES.map((r) => (
                <button key={r} type="button" className={`chip ${r === days ? 'active' : ''}`} aria-pressed={r === days} onClick={() => setDays(r)}>{r} ngày</button>
              ))}
            </div>
          </div>
          <div className="stats stats-5">
            <div className="stat">Ứng dụng<b>{o.apps}</b>{o.paused_apps > 0 && <small>{o.paused_apps} đang tạm dừng</small>}</div>
            <div className="stat">Người dùng<b>{o.users}</b>{o.locked > 0 && <small>{o.locked} bị khoá</small>}</div>
            <div className="stat">Mới trong {days} ngày<b>{o.new_users}</b><small>người đăng ký</small></div>
            <div className="stat">Hoạt động 7 ngày<b>{o.active_users}</b><small>có đăng nhập</small></div>
            <div className="stat">Tài nguyên<b>{o.entities}</b><small>nút trên cây</small></div>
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
          {/* Mobile không có sidebar nên vẫn cần danh sách app ở đây; desktop ẩn đi */}
          <section className="only-mobile stack">
            <div className="section-head"><h2>Ứng dụng</h2></div>
            <div className="toolbar"><UrlSearch placeholder="Tìm ứng dụng" /></div>
            {shown.length === 0 ? <Empty>Không có ứng dụng nào khớp “{q}”.</Empty> : (
              <List grid>
                {shown.map((a) => (
                  <ListRow key={a.code} href={`/apps/${a.code}/overview`} leading={<Avatar name={a.name} />} title={a.name}
                    sub={`${a.code} · ${a.users} người dùng · ${a.active_users} hoạt động 7 ngày · ${a.entities} tài nguyên`}
                    meta={a.status !== 'active' && <Pill tone="amber">Tạm dừng</Pill>} />
                ))}
              </List>
            )}
          </section>
        </>
      ))}
      {creating && <CreateAppDrawer />}
    </>
  )
}
