import { NextResponse, type NextRequest } from 'next/server'
import { LOGIN_PATH, PUBLIC_PATHS } from '@/config'
import { COOKIE } from './env'
import { requestTokens, sessionCookies } from './token'

const toLogin = (req: NextRequest): NextResponse => {
  const res = NextResponse.redirect(new URL(LOGIN_PATH, req.url))
  Object.values(COOKIE).forEach((name) => res.cookies.delete(name))
  return res
}

/**
 * Cổng đăng nhập: chưa có phiên → /login; access token (cookie) hết hạn nhưng còn refresh token →
 * xoay token ngay tại đây rồi chuyển cookie mới cho chính request này (server component đọc được).
 */
export async function authMiddleware(req: NextRequest): Promise<NextResponse> {
  if (PUBLIC_PATHS.includes(req.nextUrl.pathname) || req.cookies.has(COOKIE.access)) return NextResponse.next()
  const refresh = req.cookies.get(COOKIE.refresh)?.value
  if (!refresh) return toLogin(req)
  try {
    const cookies = sessionCookies(await requestTokens('/auth/refresh', { refresh_token: refresh }))
    // cookie mới phải nằm trong header của chính request này thì Server Component mới đọc được
    cookies.forEach((c) => req.cookies.set(c.name, c.value))
    const headers = new Headers(req.headers)
    headers.set('cookie', req.cookies.getAll().map((c) => `${c.name}=${c.value}`).join('; '))
    const res = NextResponse.next({ request: { headers } })
    cookies.forEach((c) => res.cookies.set(c.name, c.value, c.options))
    return res
  } catch {
    return toLogin(req)
  }
}
