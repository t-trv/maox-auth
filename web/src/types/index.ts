import type { LucideIcon } from 'lucide-react'
import type { components } from './api'

/** Schema sinh tự động từ OpenAPI của FastAPI (`npm run gen:api`); feature dùng lại qua `Schemas['TênOut']`. */
export type Schemas = components['schemas']

export interface NavItem {
  to: string
  label: string
  icon: LucideIcon
  /** Mặc định: đúng `to` hoặc trang con của nó. */
  active?: (path: string) => boolean
}

export type Tone = 'gray' | 'green' | 'amber' | 'red'

export interface RowAction {
  label: string
  run: () => Promise<unknown> | void
  danger?: boolean
  hidden?: boolean
  /** Có thì hỏi xác nhận trước khi chạy (hành động phá huỷ) */
  confirm?: string
}
