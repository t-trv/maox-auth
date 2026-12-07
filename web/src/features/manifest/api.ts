import { api } from '@/lib'
import type { ManifestHistoryItem, ManifestState } from './types'

export const getManifest = (code: string) => api<ManifestState>('GET', `/apps/${code}/manifest`)
export const getManifestHistory = (code: string) => api<ManifestHistoryItem[]>('GET', `/apps/${code}/manifest/history`)
