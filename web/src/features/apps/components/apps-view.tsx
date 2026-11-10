'use client'

import { Plus } from 'lucide-react'
import { PageHeader } from '@/components'
import { AddButton, Avatar, Empty, List, ListRow, Pill, UrlSearch, queryGate } from '@/components/ui'
import { NEW_APP_HREF } from '@/config'
import { useApps } from '../hooks/use-apps'
import { CreateAppDrawer } from './create-app-drawer'

export function AppsView({ creating, q }: { creating: boolean; q: string }) {
  const apps = useApps()
  const wait = queryGate(apps)
  const shown = (apps.data ?? []).filter((a) => (a.name + a.code).toLowerCase().includes(q.toLowerCase()))
  return (
    <>
      <PageHeader title="Ứng dụng" />
      <div className="toolbar">
        <UrlSearch placeholder="Tìm ứng dụng" />
        <AddButton label="Tạo ứng dụng" href={NEW_APP_HREF} Glyph={Plus} />
      </div>
      {wait ?? (shown.length === 0 ? (
        <Empty>{apps.data?.length ? 'Không có ứng dụng nào khớp.' : 'Chưa có ứng dụng. Tạo ứng dụng đầu tiên để lấy mã và API key.'}</Empty>
      ) : (
        <List grid>
          {shown.map((a) => (
            <ListRow key={a.code} href={`/apps/${a.code}/overview`} leading={<Avatar name={a.name} />} title={a.name}
              sub={`${a.code} · ${a.users} người dùng · ${a.entities} tài nguyên`} meta={a.status !== 'active' && <Pill tone="amber">Tạm dừng</Pill>} />
          ))}
        </List>
      ))}
      {creating && <CreateAppDrawer />}
    </>
  )
}
