import type { z } from 'zod'
import { APP_TZ } from '@/config'

export const initials = (name: string): string =>
  name.trim().split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).slice(-2).map((w) => [...w.replace(/^[^\p{L}\p{N}]+/u, '')][0]).join('').toUpperCase() || '?'

// Luôn theo múi giờ cố định để server và trình duyệt hiển thị giống nhau (tránh lệch hydration)
export const formatDate = (iso: string): string => new Date(iso).toLocaleDateString('vi-VN', { timeZone: APP_TZ })
export const formatDateTime = (iso: string): string => new Date(iso).toLocaleString('vi-VN', { timeZone: APP_TZ })

export const displayName = (me: { name: string; email?: string | null; username?: string | null }): string =>
  me.name || me.email?.split('@')[0] || me.username || ''

/** Kiểm dữ liệu form bằng zod; sai thì ném Error với thông điệp đầu tiên (Drawer / form tự hiển thị). */
export function parseForm<S extends z.ZodType>(schema: S, value: unknown): z.output<S> {
  const r = schema.safeParse(value)
  if (!r.success) throw new Error(r.error.issues[0]?.message ?? 'Dữ liệu không hợp lệ')
  return r.data
}
