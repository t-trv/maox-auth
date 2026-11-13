'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import { deleteUser, listUsers, patchUser, purgeUser, restoreUser, setUserRole } from '../api'

export const useAppUsers = (code: string) => useQuery({ queryKey: qk.appData(code, 'users'), queryFn: () => listUsers(code) })
export const useTrashUsers = (code: string) => useQuery({ queryKey: qk.appData(code, 'users-trash'), queryFn: () => listUsers(code, true) })
const BOTH = (code: string) => [qk.appData(code, 'users'), qk.appData(code, 'users-trash')]
export const useDeleteUser = (code: string) => useApiMutation((id: string) => deleteUser(code, id), BOTH(code))
export const useRestoreUser = (code: string) => useApiMutation((id: string) => restoreUser(code, id), BOTH(code))
export const usePurgeUser = (code: string) => useApiMutation((id: string) => purgeUser(code, id), BOTH(code))
export const usePatchUser = (code: string) =>
  useApiMutation((v: { id: string; status?: 'active' | 'locked'; is_superuser?: boolean }) => { const { id, ...body } = v; return patchUser(code, id, body) }, [qk.appData(code, 'users')])
export const useSetUserRole = (code: string) =>
  useApiMutation((v: { id: string; role_code: string | null }) => setUserRole(code, v.id, v.role_code), [qk.appData(code, 'users')])
