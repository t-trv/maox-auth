import { NextResponse, type NextRequest } from 'next/server'
import { LOGIN_PATH, PUBLIC_PATHS } from '@/config'
import { COOKIE } from '@/lib/env'

/** Cổng đăng nhập cho trang: chưa có cookie phiên → /login. Việc refresh token do route proxy `/api/*` lo. */
export function middleware(req: NextRequest) {
  if (PUBLIC_PATHS.includes(req.nextUrl.pathname) || req.cookies.has(COOKIE.access) || req.cookies.has(COOKIE.refresh)) return NextResponse.next()
  return NextResponse.redirect(new URL(LOGIN_PATH, req.url))
}

export const config = { matcher: ['/((?!api|_next/static|_next/image|manifest.webmanifest|pwa-icon|mail|media|.*\\.(?:png|svg|ico)$).*)'] }
