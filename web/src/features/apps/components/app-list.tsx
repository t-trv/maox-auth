'use client'

import { Plus } from 'lucide-react'
import Link from 'next/link'
import { PageHeader } from '@/components'
import { AddButton, Avatar, Empty, List, ListRow, Pill, UrlSearch, queryGate } from '@/components/ui'
import { NEW_APP_HREF } from '@/config'
import { useApps } from '../hooks/use-apps'

/** Danh sách app để chọn (mobile, mục "Ứng dụng" ở thanh dưới; desktop đã có sẵn ở sidebar). */
export function AppList({ q }: { q: string }) {
  const apps = useApps()
  const needle = q.trim().toLowerCase()
  const shown = (apps.data ?? []).filter((a) => (a.name + a.code).toLowerCase().includes(needle))
  return (
    <>
      <PageHeader title="Ứng dụng" actions={<AddButton label="Tạo ứng dụng" href={NEW_APP_HREF} Glyph={Plus} />} />
      {queryGate(apps) ?? (apps.data?.length === 0 ? (
        <Empty>Chưa có ứng dụng. <Link href={NEW_APP_HREF}><b>Tạo ứng dụng đầu tiên</b></Link> để lấy mã và API key.</Empty>
      ) : (
        <>
          <div className="toolbar"><UrlSearch placeholder="Tìm ứng dụng" /></div>
          {shown.length === 0 ? <Empty>Không có ứng dụng nào khớp “{q}”.</Empty> : (
            <List grid>
              {shown.map((a) => (
                <ListRow key={a.code} href={`/apps/${a.code}/overview`} leading={<Avatar name={a.name} />} title={a.name}
                  sub={`${a.code} · ${a.users} người dùng · ${a.entities} tài nguyên`}
                  meta={a.status !== 'active' && <Pill tone="amber">Tạm dừng</Pill>} />
              ))}
            </List>
          )}
        </>
      ))}
    </>
  )
}
