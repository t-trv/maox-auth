import { Box, ChevronLeft, EllipsisVertical, History, Layers, LayoutGrid, LogOut, Plug, Plus, ScrollText, Search, ShieldCheck, User, Users, type LucideIcon } from 'lucide-react'

const ICONS: Record<string, LucideIcon> = {
  search: Search, plus: Plus, dots: EllipsisVertical, logout: LogOut, back: ChevronLeft,
  apps: LayoutGrid, user: User, layers: Layers, shield: ShieldCheck, users: Users, policy: ScrollText, plug: Plug, history: History,
}

export function Icon({ name, size = 20 }: { name: string; size?: number }) {
  const Glyph = ICONS[name] ?? Box
  return <Glyph size={size} strokeWidth={1.75} aria-hidden />
}
