'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import { listUserRoles, listUsers, patchUser, setUserRole } from '../api'

export const useAppUsers = (code: string) => useQuery({ queryKey: qk.appData(code, 'users'), queryFn: () => listUsers(code) })
export const useUserRoles = (code: string, id: string) => useQuery({ queryKey: qk.appData(code, `user-roles-${id}`), queryFn: () => listUserRoles(code, id) })
export const usePatchUser = (code: string) =>
  useApiMutation((v: { id: string; status?: 'active' | 'locked'; is_superuser?: boolean }) => { const { id, ...body } = v; return patchUser(code, id, body) }, [qk.appData(code, 'users')])
export const useSetUserRole = (code: string) =>
  useApiMutation((v: { id: string; role_code: string | null; expires_at: string | null }) => setUserRole(code, v.id, v.role_code, v.expires_at), [qk.appData(code, 'users')])
