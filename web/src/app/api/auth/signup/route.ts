import { NextResponse } from 'next/server'
import { CORE_APP_CODE } from '@/config'
import { upstream } from '@/lib/server'

/** Đăng ký tài khoản Core (app_code do server đặt, client không chọn được). */
export async function POST(req: Request) {
  const body = (await req.json()) as Record<string, unknown>
  const res = await upstream('/auth/signup', { method: 'POST', json: { ...body, app_code: CORE_APP_CODE } })
  return new NextResponse(res.status === 204 ? null : res.body, { status: res.status, headers: { 'Content-Type': 'application/json' } })
}
