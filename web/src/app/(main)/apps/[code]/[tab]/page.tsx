import { notFound } from 'next/navigation'
import { AppDetailView } from '@/components'
import { isAppTab } from '@/config'

export default async function Page({ params }: { params: Promise<{ code: string; tab: string }> }) {
  const { code, tab } = await params
  if (!isAppTab(tab)) notFound()
  return <AppDetailView code={code} tab={tab} />
}
