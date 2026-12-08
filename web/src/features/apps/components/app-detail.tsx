'use client'

import type { ReactNode } from 'react'
import { PageHeader } from '@/components'
import { Empty, Loading, PanelSection, Pill, queryGateAs } from '@/components/ui'
import { APP_TABS, type AppTab } from '@/config'
import { TreeTab } from '@/features/entities'
import { AuditTab } from '@/features/events'
import { ManifestTab } from '@/features/manifest'
import { PermissionsTab, PoliciesTab, RolesTab, TypesTab } from '@/features/rbac'
import { UsersTab } from '@/features/users'
import { ApiError } from '@/lib'
import { useApp } from '../hooks/use-apps'
import type { AppDetail as AppDetailData } from '../types'
import { AppTabs } from './app-tabs'
import { IntegrationTab } from './integration-tab'
import { OverviewSkeleton, OverviewTab } from './overview-tab'
import { SignupTab } from './signup-tab'

type TabProps = { code: string; app: AppDetailData; q?: string }

/** Mỗi mục một tab riêng; phần cài đặt của một mục nằm ngay trong tab đó (block trên), danh sách ở block dưới. */
const TAB_VIEW: Record<AppTab, (p: TabProps) => ReactNode> = {
  overview: OverviewTab,
  users: (p) => (
    <>
      <PanelSection title="Đăng ký"><SignupTab code={p.code} app={p.app} /></PanelSection>
      <PanelSection title="Danh sách người dùng"><UsersTab code={p.code} q={p.q} /></PanelSection>
    </>
  ),
  resources: (p) => <TreeTab code={p.code} />,
  types: (p) => <TypesTab code={p.code} />,
  access: (p) => <PermissionsTab code={p.code} q={p.q} />,
  roles: (p) => <RolesTab code={p.code} />,
  policies: (p) => <PoliciesTab code={p.code} />,
  system: (p) => <IntegrationTab code={p.code} app={p.app} />,
  manifest: (p) => <ManifestTab code={p.code} />,
  audit: (p) => <AuditTab code={p.code} />,
}

export function AppDetailView({ code, tab, q }: { code: string; tab: AppTab; q?: string }) {
  const app = useApp(code)
  const tabLabel = APP_TABS.find(([t]) => t === tab)?.[1]
  if (app.error instanceof ApiError && app.error.status === 404) return <><PageHeader title="Không tìm thấy" /><Empty>Không tìm thấy ứng dụng “{code}”.</Empty></>
  const wait = queryGateAs(tab === 'overview' ? <OverviewSkeleton /> : <Loading />, app)
  if (wait || !app.data) return <><PageHeader title={code} sub={tabLabel} /><div className="apptabs"><AppTabs code={code} active={tab} /></div>{wait}</>
  const Main = TAB_VIEW[tab]
  const props = { code, app: app.data, q }
  const active = app.data.status === 'active'
  return (
    <>
      <PageHeader title={app.data.name} sub={tabLabel} actions={<Pill tone={active ? 'green' : 'amber'}>{active ? 'Hoạt động' : 'Tạm dừng'}</Pill>} />
      <div className="apptabs"><AppTabs code={code} active={tab} /></div>
      <Main {...props} />
    </>
  )
}
