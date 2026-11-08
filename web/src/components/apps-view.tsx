import Link from 'next/link'
import { Card, Empty, Icon, Pill, UrlSearch } from '@/components/ui'
import { NEW_APP_HREF } from '@/config'
import { serverApi } from '@/server'
import type { AppRow } from '@/types'
import { CreateAppDrawer } from './create-app-drawer'

export async function AppsView({ creating, q }: { creating: boolean; q: string }) {
  const apps = await serverApi<AppRow[]>('/apps')
  const shown = apps.filter((a) => (a.name + a.code).toLowerCase().includes(q.toLowerCase()))
  return (
    <>
      <div className="row between">
        <h1 className="page-title">Ứng dụng</h1>
        <Link href={NEW_APP_HREF} className="btn"><Icon name="plus" size={16} />Tạo ứng dụng</Link>
      </div>
      <div className="sp-top"><UrlSearch placeholder="Tìm ứng dụng" /></div>
      {shown.length === 0 ? (
        <Card><Empty>{apps.length ? 'Không có ứng dụng nào khớp.' : 'Chưa có ứng dụng. Tạo ứng dụng đầu tiên để lấy mã và API key.'}</Empty></Card>
      ) : (
        <div className="grid">
          {shown.map((a) => (
            <Link key={a.code} href={`/apps/${a.code}/overview`} className="tile">
              <div className="row between">
                <span className="tile-title">{a.name}</span>
                {a.status !== 'active' && <Pill tone="amber">Tạm dừng</Pill>}
              </div>
              <span className="muted">{a.code}</span>
              <span className="muted small">{a.users} người dùng · {a.entities} tài nguyên</span>
            </Link>
          ))}
        </div>
      )}
      {creating && <CreateAppDrawer />}
    </>
  )
}
