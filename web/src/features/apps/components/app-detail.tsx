'use client'

import type { ReactNode } from 'react'
import { PageHeader } from '@/components'
import { Empty, Pill, queryGate } from '@/components/ui'
import { HOME_PATH, type AppTab } from '@/config'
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
import { OverviewTab } from './overview-tab'

type TabProps = { code: string; app: AppDetailData; q?: string }
const TAB_VIEW: Record<AppTab, (p: TabProps) => ReactNode> = {
  overview: OverviewTab, users: UsersTab, tree: TreeTab, types: TypesTab, roles: RolesTab, permissions: PermissionsTab, policies: PoliciesTab, audit: AuditTab, integration: IntegrationTab, manifest: ManifestTab,
}

export function AppDetailView({ code, tab, q }: { code: string; tab: AppTab; q?: string }) {
  const app = useApp(code)
  if (app.error instanceof ApiError && app.error.status === 404) return <><PageHeader title="Không tìm thấy" back={HOME_PATH} /><Empty>Không tìm thấy ứng dụng “{code}”.</Empty></>
  const wait = queryGate(app)
  if (wait || !app.data) return <><PageHeader title={code} back={HOME_PATH} />{wait}</>
  const Tab = TAB_VIEW[tab]
  const active = app.data.status === 'active'
  return (
    <>
      <PageHeader title={app.data.name} back={HOME_PATH} actions={<Pill tone={active ? 'green' : 'amber'}>{active ? 'Hoạt động' : 'Tạm dừng'}</Pill>} />
      <AppTabs code={code} active={tab} />
      <Tab code={code} app={app.data} q={q} />
    </>
  )
}
