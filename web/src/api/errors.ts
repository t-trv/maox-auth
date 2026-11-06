import type { ApiErrorBody } from '@/types'

export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string) {
    super(message)
  }
}

export async function errorOf(res: Response): Promise<ApiError> {
  try {
    const body = (await res.json()) as ApiErrorBody
    return new ApiError(res.status, body.detail.code, body.detail.message)
  } catch {
    return new ApiError(res.status, `HTTP_${res.status}`, `Lỗi ${res.status}`)
  }
}
