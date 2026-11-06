import Link from 'next/link'
import { SideNav, UserMenu } from '@/components/ui'
import { HOME_PATH } from '@/config'
import { getMe } from '@/server'
import { displayName } from '@/utils'

export async function Sidebar() {
  const me = await getMe()
  return (
    <aside className="sidebar">
      <Link href={HOME_PATH} className="brand">Maox</Link>
      <SideNav />
      <UserMenu name={displayName(me)} email={me.email ?? ''} />
    </aside>
  )
}
