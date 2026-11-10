'use client'

import { useQuery } from '@tanstack/react-query'
import { qk } from '@/lib'
import { listAudit } from '../api'

export const useAudit = (code: string) => useQuery({ queryKey: qk.appData(code, 'audit'), queryFn: () => listAudit(code) })
