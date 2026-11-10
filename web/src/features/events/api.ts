import { api } from '@/lib'
import type { AuditLog } from './types'

export const listAudit = (code: string) => api<AuditLog[]>('GET', `/apps/${code}/audit`)
