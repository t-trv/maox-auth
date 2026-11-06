import { ACCESS_COOKIE_MARGIN_S, API_PREFIX, REFRESH_COOKIE_DAYS } from '@/config'
import { ApiError, errorOf } from '@/api/errors'
import type { TokenResponse } from '@/types'
import { API_URL, COOKIE, COOKIE_SECURE } from './env'

/** Gọi API từ server; lỗi mạng → ApiError NETWORK. */
export async function apiFetch(path: string, init: RequestInit & { json?: unknown } = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  let body = init.body
  if (init.json !== undefined) {
    headers.set('Content-Type', 'application/json')
    body = JSON.stringify(init.json)
  }
  try {
    return await fetch(`${API_URL}${API_PREFIX}${path}`, { ...init, headers, body, cache: 'no-store' })
  } catch {
    throw new ApiError(0, 'NETWORK', 'Không kết nối được máy chủ API.')
  }
}

/** Đăng nhập / refresh bằng refresh token trong body (server giữ nó trong cookie HttpOnly của chính web này). */
export async function requestTokens(path: '/auth/login' | '/auth/refresh', json: unknown): Promise<TokenResponse> {
  const res = await apiFetch(path, { method: 'POST', json })
  if (!res.ok) throw await errorOf(res)
  return (await res.json()) as TokenResponse
}

interface CookieSpec {
  name: string
  value: string
  options: { httpOnly: true; sameSite: 'lax'; secure: boolean; path: '/'; maxAge: number }
}

export function sessionCookies(t: TokenResponse): CookieSpec[] {
  const base = { httpOnly: true, sameSite: 'lax', secure: COOKIE_SECURE, path: '/' } as const
  const refreshAge = REFRESH_COOKIE_DAYS * 86400
  const out: CookieSpec[] = [{ name: COOKIE.access, value: t.access_token, options: { ...base, maxAge: Math.max(t.expires_in - ACCESS_COOKIE_MARGIN_S, 30) } }]
  if (t.refresh_token) {
    out.push({ name: COOKIE.refresh, value: t.refresh_token, options: { ...base, maxAge: refreshAge } })
  }
  return out
}
