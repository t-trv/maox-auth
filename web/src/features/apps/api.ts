import { api } from '@/lib'
import type { ApiKeyInput, CreateAppInput } from './schemas'
import type { ApiKey, ApiKeyCreated, AppDetail, AppRow } from './types'

export const listApps = () => api<AppRow[]>('GET', '/apps')
export const getApp = (code: string) => api<AppDetail>('GET', `/apps/${code}`)
export const createApp = (body: CreateAppInput) => api('POST', '/apps', body)
export const patchApp = (code: string, body: { status?: 'active' | 'paused' }) => api('PATCH', `/apps/${code}`, body)
export const deleteApp = (code: string) => api('DELETE', `/apps/${code}`)

export const listKeys = (code: string) => api<ApiKey[]>('GET', `/apps/${code}/keys`)
export const createKey = (code: string, body: ApiKeyInput) => api<ApiKeyCreated>('POST', `/apps/${code}/keys`, body)
export const revokeKey = (code: string, id: string) => api('DELETE', `/apps/${code}/keys/${id}`)
