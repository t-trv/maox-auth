import { notFound, redirect } from 'next/navigation'
import { isAppTab, LEGACY_TABS } from '@/config'
import { AppDetailView } from '@/features/apps'

export default async function Page({ params, searchParams }: { params: Promise<{ code: string; tab: string }>; searchParams: Promise<{ q?: string }> }) {
  const [{ code, tab }, { q }] = await Promise.all([params, searchParams])
  const old = LEGACY_TABS[tab]
  if (old) redirect(`/apps/${code}/${old}${q ? `?q=${encodeURIComponent(q)}` : ''}`)
  if (!isAppTab(tab)) notFound()
  return <AppDetailView code={code} tab={tab} q={q} />
}
