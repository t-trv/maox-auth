'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import { addMember, changeMemberRole, listAccess, listEntities, removeMember } from '../api'

export const useEntities = (code: string) => useQuery({ queryKey: qk.appData(code, 'entities'), queryFn: () => listEntities(code) })
export const useAccess = (code: string, id: string) => useQuery({ queryKey: [...qk.appData(code, 'entities'), id, 'access'], queryFn: () => listAccess(code, id) })

// Gán vai trò còn ảnh hưởng cột "vai trò" của tab Người dùng nên làm mới cả app
export const useAddMember = (code: string, id: string) => useApiMutation((v: { email: string; role_code: string; expires_at?: string | null }) => addMember(code, id, v), [qk.app(code)])
export const useChangeMemberRole = (code: string, id: string) => useApiMutation((v: { memberId: string; role_code: string; expires_at: string | null }) => changeMemberRole(code, id, v.memberId, v.role_code, v.expires_at), [qk.app(code)])
export const useRemoveMember = (code: string, id: string) => useApiMutation((memberId: string) => removeMember(code, id, memberId), [qk.app(code)])
