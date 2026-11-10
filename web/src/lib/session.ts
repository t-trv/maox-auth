import { NextResponse } from 'next/server'
import { ACCESS_COOKIE_MARGIN_S, API_PREFIX, REFRESH_COOKIE_DAYS } from '@/config'
import { COOKIE, env } from './env'

export interface TokenResponse {
  access_token: string
  expires_in: number
  refresh_token?: string
}

/** Gọi Maox Auth API từ server Next. Lỗi mạng → 502 để client hiển thị được. */
export async function upstream(path: string, init: RequestInit & { json?: unknown } = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  let body = init.body
  if (init.json !== undefined) {
    headers.set('Content-Type', 'application/json')
    body = JSON.stringify(init.json)
  }
  try {
    return await fetch(`${env.API_URL}${API_PREFIX}${path}`, { ...init, headers, body, cache: 'no-store' })
  } catch {
    return Response.json({ detail: { code: 'NETWORK', message: 'Không kết nối được máy chủ API.' } }, { status: 502 })
  }
}

/** Ghi hai cookie phiên (HttpOnly) vào response. */
export function setSession(res: NextResponse, t: TokenResponse): void {
  const base = { httpOnly: true, sameSite: 'lax', secure: env.COOKIE_SECURE === '1', path: '/' } as const
  res.cookies.set(COOKIE.access, t.access_token, { ...base, maxAge: Math.max(t.expires_in - ACCESS_COOKIE_MARGIN_S, 30) })
  if (t.refresh_token) res.cookies.set(COOKIE.refresh, t.refresh_token, { ...base, maxAge: REFRESH_COOKIE_DAYS * 86400 })
}

export function clearSession(res: NextResponse): void {
  Object.values(COOKIE).forEach((name) => res.cookies.delete(name))
}

/** Đổi refresh token lấy cặp token mới; null nếu không còn hiệu lực. */
export async function refreshTokens(refresh: string): Promise<TokenResponse | null> {
  const res = await upstream('/auth/refresh', { method: 'POST', json: { refresh_token: refresh } })
  return res.ok ? ((await res.json()) as TokenResponse) : null
}
