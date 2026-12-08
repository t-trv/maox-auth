import { AppList } from '@/features/apps'

export default async function Page({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const { q } = await searchParams
  return <AppList q={q ?? ''} />
}
