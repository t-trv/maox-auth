import { api } from '@/lib'
import type { AccessRow, TreeNode } from './types'

const base = (code: string) => `/apps/${code}/entities`

export const listEntities = (code: string) => api<TreeNode[]>('GET', base(code))
export const listAccess = (code: string, id: string) => api<AccessRow[]>('GET', `${base(code)}/${id}/access`)
export const addMember = (code: string, id: string, body: { email: string; role_code: string; expires_at?: string | null }) => api('POST', `${base(code)}/${id}/members`, body)
export const changeMemberRole = (code: string, id: string, memberId: string, role_code: string, expires_at: string | null) => api('PATCH', `${base(code)}/${id}/members/${memberId}`, { role_code, expires_at })
export const removeMember = (code: string, id: string, memberId: string) => api('DELETE', `${base(code)}/${id}/members/${memberId}`)
