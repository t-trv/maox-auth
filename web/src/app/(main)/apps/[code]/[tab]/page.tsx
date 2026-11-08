import { notFound } from 'next/navigation'
import { AppDetailView } from '@/components'
import { isAppTab } from '@/config'

export default async function Page({ params, searchParams }: { params: Promise<{ code: string; tab: string }>; searchParams: Promise<{ q?: string }> }) {
  const [{ code, tab }, { q }] = await Promise.all([params, searchParams])
  if (!isAppTab(tab)) notFound()
  return <AppDetailView code={code} tab={tab} q={q} />
}
