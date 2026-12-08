'use client'

import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import * as api from '../api'
import type { ApiKeyInput, CreateAppInput, InviteInput, ManagerInput } from '../schemas'
import type { AppSignupPatch } from '../types'

export const useApps = () => useQuery({ queryKey: qk.apps, queryFn: api.listApps })
export const useOverview = (days: number) => useQuery({ queryKey: qk.overview(days), queryFn: () => api.getOverview(days), placeholderData: keepPreviousData })
export const useApp = (code: string) => useQuery({ queryKey: qk.app(code), queryFn: () => api.getApp(code) })
export const useAppStats = (code: string, days: number) => useQuery({ queryKey: [...qk.appData(code, 'stats'), days], queryFn: () => api.getAppStats(code, days), placeholderData: keepPreviousData })
export const useApiKeys = (code: string) => useQuery({ queryKey: qk.appData(code, 'keys'), queryFn: () => api.listKeys(code) })

export const useCreateApp = () => useApiMutation((v: CreateAppInput) => api.createApp(v), [qk.apps])
export const useSetAppStatus = (code: string) => useApiMutation((status: 'active' | 'paused') => api.patchApp(code, { status }), [qk.apps, qk.app(code)])
export const useDeleteApp = (code: string) => useApiMutation((confirm: string) => api.deleteApp(code, confirm), [qk.apps])
export const useCreateKey = (code: string) => useApiMutation((v: ApiKeyInput) => api.createKey(code, v), [qk.appData(code, 'keys')])
export const useRevokeKey = (code: string) => useApiMutation((id: string) => api.revokeKey(code, id), [qk.appData(code, 'keys')])

const MANAGERS = (code: string) => [qk.appData(code, 'managers')]
export const useManagers = (code: string) => useQuery({ queryKey: qk.appData(code, 'managers'), queryFn: () => api.listManagers(code) })
export const useAddManager = (code: string) => useApiMutation((v: ManagerInput) => api.addManager(code, v), MANAGERS(code))
export const useRemoveManager = (code: string) => useApiMutation((id: string) => api.removeManager(code, id), MANAGERS(code))

export const useSetSignup = (code: string) => useApiMutation((v: AppSignupPatch) => api.patchSignup(code, v), [qk.apps, qk.app(code)])
const INVITES = (code: string) => [qk.appData(code, 'invitations')]
export const useInvitations = (code: string) => useQuery({ queryKey: qk.appData(code, 'invitations'), queryFn: () => api.listInvitations(code) })
export const useCreateInvitation = (code: string) => useApiMutation((v: InviteInput) => api.createInvitation(code, v), INVITES(code))
export const useDeleteInvitation = (code: string) => useApiMutation((id: string) => api.deleteInvitation(code, id), INVITES(code))
