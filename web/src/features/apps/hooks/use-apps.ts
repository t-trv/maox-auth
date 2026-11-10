'use client'

import { useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import * as api from '../api'
import type { ApiKeyInput, CreateAppInput } from '../schemas'

export const useApps = () => useQuery({ queryKey: qk.apps, queryFn: api.listApps })
export const useApp = (code: string) => useQuery({ queryKey: qk.app(code), queryFn: () => api.getApp(code) })
export const useApiKeys = (code: string) => useQuery({ queryKey: qk.appData(code, 'keys'), queryFn: () => api.listKeys(code) })

export const useCreateApp = () => useApiMutation((v: CreateAppInput) => api.createApp(v), [qk.apps])
export const useSetAppStatus = (code: string) => useApiMutation((status: 'active' | 'paused') => api.patchApp(code, { status }), [qk.apps, qk.app(code)])
export const useDeleteApp = (code: string) => useApiMutation(() => api.deleteApp(code), [qk.apps])
export const useCreateKey = (code: string) => useApiMutation((v: ApiKeyInput) => api.createKey(code, v), [qk.appData(code, 'keys')])
export const useRevokeKey = (code: string) => useApiMutation((id: string) => api.revokeKey(code, id), [qk.appData(code, 'keys')])
