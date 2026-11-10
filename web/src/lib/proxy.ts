import { NextResponse, type NextRequest } from 'next/server'
import { PROXY_PREFIXES } from '@/config'
import { COOKIE } from './env'
import { clearSession, refreshTokens, setSession, upstream, type TokenResponse } from './session'

const allowed = (segments: string[]): boolean =>
  segments.length > 0 && PROXY_PREFIXES.includes(segments[0]) && !segments.some((s) => s === '..' || s === '' || s === '.')

const send = (req: NextRequest, url: string, token: string, body: ArrayBuffer | undefined): Promise<Response> =>
  upstream(url, {
    method: req.method,
    headers: { Authorization: `Bearer ${token}`, ...(body ? { 'Content-Type': req.headers.get('content-type') ?? 'application/json' } : {}) },
    body,
  })

/**
 * Chuyển request của trình duyệt sang Maox Auth: gắn Bearer từ cookie HttpOnly.
 * Thiếu access token (đã hết hạn) hoặc bị 401 thì tự refresh một lần rồi gọi lại; cookie mới đi kèm response.
 */
export async function proxy(req: NextRequest, segments: string[]): Promise<NextResponse> {
  if (!allowed(segments)) return NextResponse.json({ detail: { code: 'NOT_FOUND', message: 'Không tìm thấy' } }, { status: 404 })
  const url = `/${segments.map(encodeURIComponent).join('/')}${req.nextUrl.search}`
  const body = req.method === 'GET' || req.method === 'HEAD' ? undefined : await req.arrayBuffer()
  let access = req.cookies.get(COOKIE.access)?.value
  const refresh = req.cookies.get(COOKIE.refresh)?.value
  let fresh: TokenResponse | null = null

  const renew = async (): Promise<boolean> => {
    fresh = refresh ? await refreshTokens(refresh) : null
    if (fresh) access = fresh.access_token
    return !!fresh
  }

  if (!access && !(await renew())) return expired()
  let res = await send(req, url, access!, body)
  if (res.status === 401 && !fresh && (await renew())) res = await send(req, url, access!, body)
  if (res.status === 401) return expired()

  const out = new NextResponse(res.status === 204 ? null : res.body, {
    status: res.status,
    headers: { 'Content-Type': res.headers.get('content-type') ?? 'application/json' },
  })
  if (fresh) setSession(out, fresh)
  return out
}

function expired(): NextResponse {
  const res = NextResponse.json({ detail: { code: 'TOKEN_MISSING', message: 'Phiên đăng nhập đã hết hạn, hãy đăng nhập lại' } }, { status: 401 })
  clearSession(res)
  return res
}
