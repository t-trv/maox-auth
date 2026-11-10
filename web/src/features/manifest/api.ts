import { api } from '@/lib'
import type { ManifestState } from './types'

export const getManifest = (code: string) => api<ManifestState>('GET', `/apps/${code}/manifest`)
