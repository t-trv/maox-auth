import type { NavItem } from '@/types'

export const HOME_PATH = '/apps'
export const NEW_APP_HREF = '/apps?new=1'

export const NAV: NavItem[] = [
  { to: '/apps', label: 'Ứng dụng', icon: 'apps' },
  { to: '/profile', label: 'Hồ sơ', icon: 'user' },
]

/** Các tab trong trang chi tiết một app: [đường dẫn, nhãn, icon] */
export const APP_TABS = [
  ['types', 'Tài nguyên', 'layers'],
  ['roles', 'Phân quyền', 'shield'],
  ['users', 'Người dùng', 'users'],
  ['policies', 'Chính sách', 'policy'],
  ['integration', 'Tích hợp', 'plug'],
  ['audit', 'Nhật ký', 'history'],
] as const

export type AppTab = (typeof APP_TABS)[number][0]
export const isAppTab = (s: string): s is AppTab => APP_TABS.some(([path]) => path === s)
