import { AppsView } from '@/features/apps'

export default async function Page({ searchParams }: { searchParams: Promise<{ new?: string; q?: string }> }) {
  const { new: creating, q } = await searchParams
  return <AppsView creating={!!creating} q={q ?? ''} />
}
