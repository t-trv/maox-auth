import type { Schemas } from '@/types'

export type ManifestState = Schemas['ManifestStateOut']
export type ManifestResult = Schemas['ManifestResult']
/** Một bản manifest đã áp dụng (lịch sử). */
export type ManifestHistoryItem = { version: number; applied_at: string; result: ManifestResult }
