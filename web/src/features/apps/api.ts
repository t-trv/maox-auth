import { api } from '@/lib'
import type { ApiKeyInput, CreateAppInput, WebhookInput } from './schemas'
import type { ApiKey, ApiKeyCreated, AppDetail, AppRow, Webhook } from './types'

export const listApps = () => api<AppRow[]>('GET', '/apps')
export const getApp = (code: string) => api<AppDetail>('GET', `/apps/${code}`)
export const createApp = (body: CreateAppInput) => api('POST', '/apps', body)
export const patchApp = (code: string, body: { status?: 'active' | 'paused' }) => api('PATCH', `/apps/${code}`, body)
export const deleteApp = (code: string) => api('DELETE', `/apps/${code}`)

export const listKeys = (code: string) => api<ApiKey[]>('GET', `/apps/${code}/keys`)
export const createKey = (code: string, body: ApiKeyInput) => api<ApiKeyCreated>('POST', `/apps/${code}/keys`, body)
export const revokeKey = (code: string, id: string) => api('DELETE', `/apps/${code}/keys/${id}`)

export const getWebhook = (code: string) => api<Webhook>('GET', `/apps/${code}/webhook`)
export const setWebhook = (code: string, body: WebhookInput) => api<Webhook>('PUT', `/apps/${code}/webhook`, body)
export const rotateWebhookSecret = (code: string) => api<Webhook>('POST', `/apps/${code}/webhook/secret`)
export const clearWebhook = (code: string) => api('DELETE', `/apps/${code}/webhook`)
