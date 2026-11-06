export interface Tenant {
  id: string
  name: string
}

export interface Me {
  id: string
  email: string | null
  username: string | null
  name: string
  app_code: string
  tenants?: Tenant[]
}

export interface TokenResponse {
  access_token: string
  expires_in: number
  refresh_token?: string
}

export interface ApiErrorBody {
  detail: { code: string; message: string }
}

export interface NavItem {
  to: string
  label: string
  icon: string
}

/** Kết quả server action: lỗi trả về dạng dữ liệu để client hiển thị (lỗi ném ra bị Next che nội dung) */
export type ActionResult<T = unknown> = { ok: true; data: T } | { ok: false; status: number; code: string; message: string }

export type HttpMethod = 'POST' | 'PUT' | 'PATCH' | 'DELETE'

export type Tone = 'gray' | 'green' | 'amber' | 'red'

export interface RowAction {
  label: string
  run: () => Promise<unknown> | void
  danger?: boolean
  hidden?: boolean
}
