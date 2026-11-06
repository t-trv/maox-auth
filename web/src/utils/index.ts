import { APP_TZ } from '@/config'

export const initials = (name: string): string =>
  name.trim().split(/\s+/).slice(-2).map((w) => w[0]).join('').toUpperCase() || '?'

// Luôn theo múi giờ cố định để server và trình duyệt hiển thị giống nhau (tránh lệch hydration)
export const formatDate = (iso: string): string => new Date(iso).toLocaleDateString('vi-VN', { timeZone: APP_TZ })
export const formatDateTime = (iso: string): string => new Date(iso).toLocaleString('vi-VN', { timeZone: APP_TZ })

export const displayName = (me: { name: string; email: string | null; username: string | null }): string =>
  me.name || me.email?.split('@')[0] || me.username || ''
