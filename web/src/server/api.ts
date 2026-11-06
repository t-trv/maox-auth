import { cache } from 'react'
import { cookies } from 'next/headers'
import { notFound, redirect } from 'next/navigation'
import { errorOf } from '@/api/errors'
import { LOGIN_PATH } from '@/config'
import type { Me } from '@/types'
import { COOKIE } from './env'
import { apiFetch } from './token'

/** Đọc dữ liệu từ Server Component. 401 → /login; 404 → trang không tìm thấy; lỗi khác ném ApiError. */
export async function serverApi<T>(path: string): Promise<T> {
  const token = (await cookies()).get(COOKIE.access)?.value
  const res = await apiFetch(path, { headers: token ? { Authorization: `Bearer ${token}` } : {} })
  if (res.ok) return (await res.json()) as T
  const err = await errorOf(res)
  if (res.status === 401) redirect(LOGIN_PATH)
  if (res.status === 404) notFound()
  throw err
}

/** Người đang đăng nhập; gọi nhiều lần trong một request chỉ tốn một lần fetch. */
export const getMe = cache(() => serverApi<Me>('/me'))
