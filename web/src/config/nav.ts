import { Boxes, CircleUser, LayoutDashboard } from 'lucide-react'
import type { NavItem } from '@/types'

export const HOME_PATH = '/apps'
/** Trang tài khoản của người đang đăng nhập (hồ sơ, đổi mật khẩu, đăng xuất). */
export const ME_PATH = '/me'
export const NEW_APP_HREF = '/apps?new=1'
/** Danh sách app (mobile không có sidebar). Không nằm dưới /apps/ để khỏi trùng mã app. */
export const APP_LIST_PATH = '/app-list'

/** `exact`: chỉ sáng khi đúng trang đó (sidebar có riêng danh sách app nên Tổng quan không sáng khi đang ở trong một app). */
export const isNavActive = (path: string, to: string, exact = false): boolean => path === to || (!exact && path.startsWith(`${to}/`))

/** Sidebar (desktop): tài khoản nằm ở chân sidebar, bấm vào là mở trang tài khoản. */
export const NAV: NavItem[] = [
  { to: HOME_PATH, label: 'Tổng quan', icon: LayoutDashboard },
]

/** Thanh dưới (mobile): không có sidebar nên thêm mục Ứng dụng (đang ở trong một app cũng sáng mục này) và Tài khoản. */
export const MOBILE_NAV: NavItem[] = [
  { ...NAV[0], active: (path) => path === HOME_PATH },
  { to: APP_LIST_PATH, label: 'Ứng dụng', icon: Boxes, active: (path) => path === APP_LIST_PATH || path.startsWith(`${HOME_PATH}/`) },
  { to: ME_PATH, label: 'Tài khoản', icon: CircleUser },
]

/** Các tab trong trang chi tiết một app: [đường dẫn, nhãn] */
export const APP_TABS = [
  ['overview', 'Tổng quan'],
  ['users', 'Người dùng'],
  ['resources', 'Tài nguyên'],
  ['types', 'Loại tài nguyên'],
  ['access', 'Phân quyền'],
  ['roles', 'Vai trò'],
  ['policies', 'Chính sách'],
  ['system', 'Hệ thống'],
  ['manifest', 'Manifest'],
  ['audit', 'Nhật ký'],
] as const

export type AppTab = (typeof APP_TABS)[number][0]
export const isAppTab = (s: string): s is AppTab => APP_TABS.some(([path]) => path === s)

/** Địa chỉ cũ (một tab một mục) -> tab mới, để link đã lưu vẫn dùng được. */
export const LEGACY_TABS: Record<string, AppTab> = {
  signup: 'users', tree: 'resources', permissions: 'access', integration: 'system',
}
