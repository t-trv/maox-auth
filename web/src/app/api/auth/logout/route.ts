import { NextResponse, type NextRequest } from 'next/server'
import { clearSession, COOKIE, upstream } from '@/lib/server'

export async function POST(req: NextRequest) {
  const access = req.cookies.get(COOKIE.access)?.value
  const refresh = req.cookies.get(COOKIE.refresh)?.value
  if (access || refresh) {
    await upstream('/auth/logout', { method: 'POST', json: { refresh_token: refresh }, headers: access ? { Authorization: `Bearer ${access}` } : {} })
  }
  const out = new NextResponse(null, { status: 204 })
  clearSession(out)
  return out
}
