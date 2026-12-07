'use client'

import { useQuery } from '@tanstack/react-query'
import { qk } from '@/lib'
import { getManifest, getManifestHistory } from '../api'

export const useManifest = (code: string) => useQuery({ queryKey: qk.appData(code, 'manifest'), queryFn: () => getManifest(code) })
export const useManifestHistory = (code: string) => useQuery({ queryKey: qk.appData(code, 'manifest-history'), queryFn: () => getManifestHistory(code) })
