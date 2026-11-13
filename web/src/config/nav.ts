import { LayoutGrid, Menu } from 'lucide-react'
import type { NavItem } from '@/types'

export const HOME_PATH = '/apps'
export const NEW_APP_HREF = '/apps?new=1'

export const isNavActive = (path: string, to: string): boolean => path === to || path.startsWith(`${to}/`)

export const NAV: NavItem[] = [
  { to: '/apps', label: 'Ứng dụng', icon: LayoutGrid },
  { to: '/profile', label: 'Thêm', icon: Menu },
]

/** Các tab trong trang chi tiết một app: [đường dẫn, nhãn] */
export const APP_TABS = [
  ['overview', 'Tổng quan'],
  ['users', 'Người dùng'],
  ['tree', 'Cây tài nguyên'],
  ['types', 'Tài nguyên'],
  ['roles', 'Vai trò'],
  ['permissions', 'Quyền'],
  ['policies', 'Chính sách'],
  ['audit', 'Nhật ký'],
  ['integration', 'Tích hợp'],
  ['manifest', 'Manifest'],
] as const

export type AppTab = (typeof APP_TABS)[number][0]
export const isAppTab = (s: string): s is AppTab => APP_TABS.some(([path]) => path === s)
