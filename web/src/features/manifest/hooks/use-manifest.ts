'use client'

import { useQuery } from '@tanstack/react-query'
import { qk } from '@/lib'
import { getManifest } from '../api'

export const useManifest = (code: string) => useQuery({ queryKey: qk.appData(code, 'manifest'), queryFn: () => getManifest(code) })
