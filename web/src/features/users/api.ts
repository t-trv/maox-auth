import { api } from '@/lib'
import type { AppUser, UserRole } from './types'

const base = (code: string) => `/apps/${code}/users`

export const listUsers = (code: string) => api<AppUser[]>('GET', base(code))
export const listUserRoles = (code: string, id: string) => api<UserRole[]>('GET', `${base(code)}/${id}/roles`)
export const patchUser = (code: string, id: string, body: { status?: 'active' | 'locked'; is_superuser?: boolean }) => api('PATCH', `${base(code)}/${id}`, body)
export const setUserRole = (code: string, id: string, role_code: string | null, expires_at: string | null) => api('PUT', `${base(code)}/${id}/role`, { role_code, expires_at })
