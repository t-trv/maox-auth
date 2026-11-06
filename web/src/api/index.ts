// Phía client: mọi thao tác ghi đi qua server action `mutate` (token nằm ở cookie HttpOnly, client không thấy).
import { mutate } from '@/actions'
import type { HttpMethod } from '@/types'
import { ApiError } from './errors'

export { ApiError }

/** Gọi API ghi dữ liệu; ném ApiError khi lỗi. Thành công thì trang hiện tại tự được làm mới. */
export async function call<T = void>(method: HttpMethod, path: string, json?: unknown): Promise<T> {
  const r = await mutate(method, path, json)
  if (!r.ok) throw new ApiError(r.status, r.code, r.message)
  return r.data as T
}
