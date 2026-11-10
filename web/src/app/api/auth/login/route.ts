import { NextResponse } from 'next/server'
import { CORE_APP_CODE } from '@/config'
import { setSession, upstream, type TokenResponse } from '@/lib/server'

/** Đăng nhập tài khoản Core: đổi mật khẩu lấy token rồi đặt vào cookie HttpOnly (token không trả về trình duyệt). */
export async function POST(req: Request) {
  const { login, password } = (await req.json()) as { login: string; password: string }
  const res = await upstream('/auth/login', { method: 'POST', json: { app_code: CORE_APP_CODE, login, password } })
  if (!res.ok) return new NextResponse(res.body, { status: res.status, headers: { 'Content-Type': 'application/json' } })
  const out = new NextResponse(null, { status: 204 })
  setSession(out, (await res.json()) as TokenResponse)
  return out
}
