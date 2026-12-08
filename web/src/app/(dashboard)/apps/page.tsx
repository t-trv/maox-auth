import { AppsView } from '@/features/apps'

export default async function Page({ searchParams }: { searchParams: Promise<{ new?: string }> }) {
  const { new: creating } = await searchParams
  return <AppsView creating={!!creating} />
}
