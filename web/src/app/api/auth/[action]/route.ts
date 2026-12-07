import { NextResponse } from 'next/server'
import { CORE_APP_CODE } from '@/config'
import { upstream } from '@/lib/server'

const ACTIONS = ['verify-email', 'resend-otp', 'forgot-password', 'check-reset-code', 'reset-password']

/** Xác minh email và quên mật khẩu của tài khoản Core (app_code do server đặt, client không chọn được). */
export async function POST(req: Request, { params }: { params: Promise<{ action: string }> }) {
  const { action } = await params
  if (!ACTIONS.includes(action)) return NextResponse.json({ detail: { code: 'NOT_FOUND', message: 'Không tìm thấy' } }, { status: 404 })
  const body = (await req.json()) as Record<string, unknown>
  const res = await upstream(`/auth/${action}`, { method: 'POST', json: { ...body, app_code: CORE_APP_CODE } })
  return new NextResponse(res.status === 204 ? null : res.body, { status: res.status, headers: { 'Content-Type': 'application/json' } })
}
