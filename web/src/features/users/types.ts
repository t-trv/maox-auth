import type { Schemas } from '@/types'

export type AppUser = Schemas['UserOut']
/** Một vai trò đã gán cho người dùng; entity_id rỗng = toàn ứng dụng. */
export type UserRole = {
  id: string
  role_code: string
  role_name: string
  entity_id: string | null
  entity_name: string | null
  entity_type: string | null
  expires_at: string | null
  expired: boolean
}
