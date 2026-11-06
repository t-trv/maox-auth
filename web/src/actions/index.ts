'use server'

import { cookies } from 'next/headers'
import { revalidatePath } from 'next/cache'
import { ApiError, errorOf } from '@/api/errors'
import { CORE_APP_CODE, MUTABLE_PREFIXES } from '@/config'
import { COOKIE } from '@/server/env'
import { apiFetch, requestTokens, sessionCookies } from '@/server/token'
import type { ActionResult, HttpMethod } from '@/types'

async function run<T>(fn: () => Promise<T>): Promise<ActionResult<T>> {
  try {
    return { ok: true, data: await fn() }
  } catch (e) {
    if (e instanceof ApiError) return { ok: false, status: e.status, code: e.code, message: e.message }
    throw e
  }
}

const allowed = (path: string): boolean =>
  !path.includes('..') && !path.includes('//') && MUTABLE_PREFIXES.some((p) => path === p || path.startsWith(`${p}/`))

/** Ghi dữ liệu bằng token của người dùng (cookie HttpOnly), rồi làm mới các trang đang xem. */
export async function mutate(method: HttpMethod, path: string, json?: unknown): Promise<ActionResult> {
  return run(async () => {
    if (!allowed(path)) throw new ApiError(400, 'PATH_NOT_ALLOWED', 'Đường dẫn không hợp lệ')
    const token = (await cookies()).get(COOKIE.access)?.value
    if (!token) throw new ApiError(401, 'TOKEN_MISSING', 'Phiên đăng nhập đã hết hạn, hãy đăng nhập lại')
    const res = await apiFetch(path, { method, json, headers: { Authorization: `Bearer ${token}` } })
    if (!res.ok) throw await errorOf(res)
    revalidatePath('/', 'layout')
    return res.status === 204 ? null : await res.json()
  })
}

export async function loginAction(login: string, password: string): Promise<ActionResult> {
  return run(async () => {
    const t = await requestTokens('/auth/login', { app_code: CORE_APP_CODE, login, password })
    const store = await cookies()
    sessionCookies(t).forEach((c) => store.set(c.name, c.value, c.options))
    return null
  })
}

export async function signupAction(json: Record<string, string>): Promise<ActionResult> {
  return run(async () => {
    const res = await apiFetch('/auth/signup', { method: 'POST', json: { ...json, app_code: CORE_APP_CODE } })
    if (!res.ok) throw await errorOf(res)
    return await res.json()
  })
}

export async function logoutAction(): Promise<void> {
  const store = await cookies()
  const access = store.get(COOKIE.access)?.value
  const refresh = store.get(COOKIE.refresh)?.value
  if (access || refresh) {
    await apiFetch('/auth/logout', {
      method: 'POST', json: { refresh_token: refresh }, headers: access ? { Authorization: `Bearer ${access}` } : {},
    }).catch(() => undefined)
  }
  Object.values(COOKIE).forEach((name) => store.delete(name))
}
