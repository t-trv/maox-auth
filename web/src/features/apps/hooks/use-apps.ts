'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import * as api from '../api'
import type { ApiKeyInput, CreateAppInput, WebhookInput } from '../schemas'

export const useApps = () => useQuery({ queryKey: qk.apps, queryFn: api.listApps })
export const useApp = (code: string) => useQuery({ queryKey: qk.app(code), queryFn: () => api.getApp(code) })
export const useApiKeys = (code: string) => useQuery({ queryKey: qk.appData(code, 'keys'), queryFn: () => api.listKeys(code) })

export const useCreateApp = () => useApiMutation((v: CreateAppInput) => api.createApp(v), [qk.apps])
export const useSetAppStatus = (code: string) => useApiMutation((status: 'active' | 'paused') => api.patchApp(code, { status }), [qk.apps, qk.app(code)])
export const useDeleteApp = (code: string) => useApiMutation(() => api.deleteApp(code), [qk.apps])
export const useCreateKey = (code: string) => useApiMutation((v: ApiKeyInput) => api.createKey(code, v), [qk.appData(code, 'keys')])
export const useRevokeKey = (code: string) => useApiMutation((id: string) => api.revokeKey(code, id), [qk.appData(code, 'keys')])

const WH = (code: string) => [qk.appData(code, 'webhook')]
export const useWebhook = (code: string) => useQuery({ queryKey: qk.appData(code, 'webhook'), queryFn: () => api.getWebhook(code) })
export const useSetWebhook = (code: string) => useApiMutation((v: WebhookInput) => api.setWebhook(code, v), WH(code))
export const useRotateWebhookSecret = (code: string) => useApiMutation(() => api.rotateWebhookSecret(code), WH(code))
export const useClearWebhook = (code: string) => useApiMutation(() => api.clearWebhook(code), WH(code))
