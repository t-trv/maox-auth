import { api } from '@/lib'
import type { AppUser } from './types'

const base = (code: string) => `/apps/${code}/users`

export const listUsers = (code: string, trash = false) => api<AppUser[]>('GET', `${base(code)}${trash ? '?trash=true' : ''}`)
export const patchUser = (code: string, id: string, body: { status?: 'active' | 'locked'; is_superuser?: boolean }) => api('PATCH', `${base(code)}/${id}`, body)
export const setUserRole = (code: string, id: string, role_code: string | null) => api('PUT', `${base(code)}/${id}/role`, { role_code })
export const deleteUser = (code: string, id: string) => api('DELETE', `${base(code)}/${id}`)
export const restoreUser = (code: string, id: string) => api('POST', `${base(code)}/${id}/restore`)
export const purgeUser = (code: string, id: string) => api('DELETE', `${base(code)}/${id}/purge`)
