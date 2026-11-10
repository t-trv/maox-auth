'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import * as api from '../api'
import type { PermissionInput, PolicyInput, RoleInput, TypeInput } from '../schemas'

// Đọc: mỗi loại dữ liệu một khoá dưới ['apps', code, …]
export const useResourceTypes = (code: string) => useQuery({ queryKey: qk.appData(code, 'types'), queryFn: () => api.listTypes(code) })
export const usePermissions = (code: string) => useQuery({ queryKey: qk.appData(code, 'permissions'), queryFn: () => api.listPermissions(code) })
export const useRoles = (code: string) => useQuery({ queryKey: qk.appData(code, 'roles'), queryFn: () => api.listRoles(code) })
export const usePolicies = (code: string) => useQuery({ queryKey: qk.appData(code, 'policies'), queryFn: () => api.listPolicies(code) })

// Ghi: xong thì làm mới mọi dữ liệu của app (loại, quyền, vai trò liên quan chéo nhau)
export const useAddType = (code: string) => useApiMutation((v: TypeInput) => api.addType(code, v), [qk.app(code)])
export const useArchiveType = (code: string) => useApiMutation((v: { type: string; archived: boolean }) => api.patchType(code, v.type, { archived: v.archived }), [qk.app(code)])
export const useDeleteType = (code: string) => useApiMutation((type: string) => api.deleteType(code, type), [qk.app(code)])

export const useAddPermission = (code: string) => useApiMutation((v: PermissionInput) => api.addPermission(code, v), [qk.app(code)])
export const useDeletePermission = (code: string) => useApiMutation((perm: string) => api.deletePermission(code, perm), [qk.app(code)])

export const useAddRole = (code: string) => useApiMutation((v: RoleInput) => api.addRole(code, v), [qk.app(code)])
export const useDeleteRole = (code: string) => useApiMutation((role: string) => api.deleteRole(code, role), [qk.app(code)])
export const useSetRolePermissions = (code: string) =>
  useApiMutation((v: { role: string; permissions: string[] }) => api.setRolePermissions(code, v.role, v.permissions), [qk.app(code)])

export const useAddPolicy = (code: string) => useApiMutation((v: PolicyInput) => api.addPolicy(code, v), [qk.app(code)])
export const useTogglePolicy = (code: string) => useApiMutation((v: { id: string; enabled: boolean }) => api.patchPolicy(code, v.id, { enabled: v.enabled }), [qk.app(code)])
export const useDeletePolicy = (code: string) => useApiMutation((id: string) => api.deletePolicy(code, id), [qk.app(code)])
