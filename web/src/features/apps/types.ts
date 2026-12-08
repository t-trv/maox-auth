import type { Schemas } from '@/types'

export type AppRow = Schemas['AppOut']
export type Overview = Schemas['OverviewOut']
export type AppStats = Schemas['AppStatsOut']
export type AppDetail = AppRow
export type SignupMode = 'public' | 'invite' | 'closed'
export type AppSignupPatch = { signup_mode?: SignupMode; default_role?: string | null }
export type Invitation = Schemas['InviteOut']
export type ApiKey = Schemas['KeyOut']
export type ApiKeyCreated = Schemas['KeyCreatedOut']
/** Chủ (tenant_owner, không gỡ được) hoặc người quản lý app (app_manager). */
export type Manager = Schemas['ManagerOut']
