import type { Schemas } from '@/types'

export type AppRow = Schemas['AppOut']
export type AppDetail = AppRow
export type ApiKey = Schemas['KeyOut']
export type ApiKeyCreated = Schemas['KeyCreatedOut']

export type Webhook = { url: string | null; events: string[] | null; has_secret: boolean; pending: number; failed: number; secret?: string | null }
