import { Icon, Pill } from '@/components/ui'
import { serverApi } from '@/server'
import Link from 'next/link'
import type { AppTab } from '@/config'
import type { AppDetail } from '@/types'
import { AuditTab } from './audit-tab'
import { IntegrationTab } from './integration-tab'
import { PoliciesTab } from './policies-tab'
import { RolesTab } from './roles-tab'
import { TypesTab } from './types-tab'
import { UsersTab } from './users-tab'

const TAB_VIEW: Record<AppTab, (p: { code: string; app: AppDetail }) => Promise<React.JSX.Element>> = {
  types: TypesTab, roles: RolesTab, users: UsersTab, policies: PoliciesTab, integration: IntegrationTab, audit: AuditTab,
}

export async function AppDetailView({ code, tab }: { code: string; tab: AppTab }) {
  const app = await serverApi<AppDetail>(`/apps/${code}`)
  const Tab = TAB_VIEW[tab]
  return (
    <>
      <Link href="/apps" className="back-link"><Icon name="back" size={16} />Ứng dụng</Link>
      <div className="row sp-top">
        <h1 className="page-title">{app.name}</h1>
        <Pill tone={app.status === 'active' ? 'green' : 'amber'}>{app.status === 'active' ? 'Hoạt động' : 'Tạm dừng'}</Pill>
      </div>
      <p className="muted page-sub">{code}</p>
      <Tab code={code} app={app} />
    </>
  )
}
