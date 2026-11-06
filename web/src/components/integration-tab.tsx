import { Card } from '@/components/ui'
import { serverApi } from '@/server'
import type { ApiKey, AppDetail } from '@/types'
import { ApiKeysCard, AppSettings } from './integration-actions'

export async function IntegrationTab({ code, app }: { code: string; app: AppDetail }) {
  const keys = await serverApi<ApiKey[]>(`/apps/${code}/keys`)
  return (
    <div className="stack">
      <Card flush><AppSettings code={code} app={app} /></Card>
      <ApiKeysCard code={code} keys={keys} />
    </div>
  )
}
