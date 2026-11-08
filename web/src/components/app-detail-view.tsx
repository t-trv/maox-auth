import { Icon, Pill } from '@/components/ui'
import { serverApi } from '@/server'
import Link from 'next/link'
import { APP_TABS, type AppTab } from '@/config'
import type { AppDetail } from '@/types'
import { AuditTab } from './audit-tab'
import { IntegrationTab } from './integration-tab'
import { OverviewTab } from './overview-tab'
import { PermissionsTab } from './permissions-tab'
import { PoliciesTab } from './policies-tab'
import { RolesTab } from './roles-tab'
import { TypesTab } from './types-tab'
import { UsersTab } from './users-tab'

const TAB_VIEW: Record<AppTab, (p: { code: string; app: AppDetail; q?: string }) => Promise<React.JSX.Element>> = {
  overview: OverviewTab, users: UsersTab, types: TypesTab, roles: RolesTab, permissions: PermissionsTab, policies: PoliciesTab, audit: AuditTab, integration: IntegrationTab,
}

export async function AppDetailView({ code, tab, q }: { code: string; tab: AppTab; q?: string }) {
  const app = await serverApi<AppDetail>(`/apps/${code}`)
  const Tab = TAB_VIEW[tab]
  return (
    <>
      <Link href="/apps" className="back-link"><Icon name="back" size={16} />Ứng dụng</Link>
      <p className="muted small crumb-line"><Link href="/apps" className="crumb">Ứng dụng</Link> / {app.name}</p>
      <div className="row">
        <h1 className="page-title">{app.name}</h1>
        <Pill tone={app.status === 'active' ? 'green' : 'amber'}>{app.status === 'active' ? 'Hoạt động' : 'Tạm dừng'}</Pill>
      </div>
      <p className="muted page-sub">{code}</p>
      <nav className="tabs">
        {APP_TABS.map(([t, label]) => <Link key={t} href={`/apps/${code}/${t}`} className={`tab ${t === tab ? 'active' : ''}`}>{label}</Link>)}
      </nav>
      <Tab code={code} app={app} q={q} />
    </>
  )
}
