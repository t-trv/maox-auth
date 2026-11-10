import { api } from '@/lib'
import type { PermissionInput, PolicyInput, RoleInput, TypeInput } from './schemas'
import type { Permission, Policy, ResourceType, Role } from './types'

const base = (code: string) => `/apps/${code}`

export const listTypes = (code: string) => api<ResourceType[]>('GET', `${base(code)}/types`)
export const addType = (code: string, body: TypeInput) => api('POST', `${base(code)}/types`, body)
export const patchType = (code: string, type: string, body: { archived: boolean }) => api('PATCH', `${base(code)}/types/${type}`, body)
export const deleteType = (code: string, type: string) => api('DELETE', `${base(code)}/types/${type}`)

export const listPermissions = (code: string) => api<Permission[]>('GET', `${base(code)}/permissions`)
export const addPermission = (code: string, body: PermissionInput) => api('POST', `${base(code)}/permissions`, body)
export const deletePermission = (code: string, perm: string) => api('DELETE', `${base(code)}/permissions/${perm}`)

export const listRoles = (code: string) => api<Role[]>('GET', `${base(code)}/roles`)
export const addRole = (code: string, body: RoleInput) => api('POST', `${base(code)}/roles`, body)
export const deleteRole = (code: string, role: string) => api('DELETE', `${base(code)}/roles/${role}`)
export const setRolePermissions = (code: string, role: string, permissions: string[]) =>
  api('PUT', `${base(code)}/roles/${role}/permissions`, { permissions })

export const listPolicies = (code: string) => api<Policy[]>('GET', `${base(code)}/policies`)
export const addPolicy = (code: string, body: PolicyInput) => api('POST', `${base(code)}/policies`, body)
export const patchPolicy = (code: string, id: string, body: { enabled: boolean }) => api('PATCH', `${base(code)}/policies/${id}`, body)
export const deletePolicy = (code: string, id: string) => api('DELETE', `${base(code)}/policies/${id}`)
