import { api } from '@/lib'
import type { ApiKeyInput, CreateAppInput, InviteInput, ManagerInput } from './schemas'
import type { ApiKey, ApiKeyCreated, AppDetail, AppRow, AppSignupPatch, AppStats, Invitation, Manager, Overview } from './types'

export const listApps = () => api<AppRow[]>('GET', '/apps')
export const getOverview = (days: number) => api<Overview>('GET', `/overview?days=${days}`)
export const getApp = (code: string) => api<AppDetail>('GET', `/apps/${code}`)
export const getAppStats = (code: string, days: number) => api<AppStats>('GET', `/apps/${code}/stats?days=${days}`)
export const createApp = (body: CreateAppInput) => api('POST', '/apps', body)
export const patchApp = (code: string, body: { status?: 'active' | 'paused' }) => api('PATCH', `/apps/${code}`, body)
export const patchSignup = (code: string, body: AppSignupPatch) => api('PATCH', `/apps/${code}`, body)
export const deleteApp = (code: string, confirm: string) => api('DELETE', `/apps/${code}?confirm=${encodeURIComponent(confirm)}`)

export const listManagers = (code: string) => api<Manager[]>('GET', `/apps/${code}/managers`)
export const addManager = (code: string, body: ManagerInput) => api<Manager>('POST', `/apps/${code}/managers`, body)
export const removeManager = (code: string, id: string) => api('DELETE', `/apps/${code}/managers/${id}`)

export const listKeys = (code: string) => api<ApiKey[]>('GET', `/apps/${code}/keys`)
export const createKey = (code: string, body: ApiKeyInput) => api<ApiKeyCreated>('POST', `/apps/${code}/keys`, body)
export const revokeKey = (code: string, id: string) => api('DELETE', `/apps/${code}/keys/${id}`)

export const listInvitations = (code: string) => api<Invitation[]>('GET', `/apps/${code}/invitations`)
export const createInvitation = (code: string, body: InviteInput) => api<Invitation>('POST', `/apps/${code}/invitations`, body)
export const deleteInvitation = (code: string, id: string) => api('DELETE', `/apps/${code}/invitations/${id}`)
