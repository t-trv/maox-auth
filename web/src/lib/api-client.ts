import { LOGIN_PATH } from '@/config'

/** Lỗi API: luôn có mã (`code`) và thông điệp tiếng Việt của server. */
export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string) {
    super(message)
  }
}

export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'

const BASE = '/api'

/**
 * Gọi API qua route proxy của Next (cùng origin). Token nằm ở cookie HttpOnly nên client không thấy;
 * proxy gắn Bearer và tự refresh. 401 sau khi proxy đã thử refresh nghĩa là hết phiên → về trang đăng nhập.
 */
export async function api<T = void>(method: HttpMethod, path: string, json?: unknown): Promise<T> {
  let res: Response
  // Blob (vd file ảnh) gửi nguyên văn kèm kiểu của nó; còn lại gửi JSON
  const raw = json instanceof Blob
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      headers: json === undefined ? undefined : { 'Content-Type': raw ? json.type : 'application/json' },
      body: json === undefined ? undefined : raw ? json : JSON.stringify(json),
    })
  } catch {
    throw new ApiError(0, 'NETWORK', 'Không kết nối được máy chủ.')
  }
  if (res.ok) return (res.status === 204 ? undefined : await res.json()) as T
  const err = await errorOf(res)
  if (res.status === 401 && typeof window !== 'undefined' && !path.startsWith('/auth/') && window.location.pathname !== LOGIN_PATH) {
    window.location.assign(LOGIN_PATH)
  }
  throw err
}

export async function errorOf(res: Response): Promise<ApiError> {
  try {
    const body = (await res.json()) as { detail: { code: string; message: string } }
    return new ApiError(res.status, body.detail.code, body.detail.message)
  } catch {
    return new ApiError(res.status, `HTTP_${res.status}`, `Lỗi ${res.status}`)
  }
}

export const errorMessage = (e: unknown): string => (e instanceof Error ? e.message : e ? String(e) : '')
