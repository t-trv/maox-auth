export interface AppRow {
  code: string
  name: string
  description: string
  status: 'active' | 'paused'
  created_at: string
  users: number
  entities: number
}

export type AppDetail = AppRow

export interface ResourceType {
  code: string
  name: string
  is_container: boolean
  source: string
  allowed_parent_types: string[] | null
  attr_schema: { key: string; label: string }[]
  archived_at: string | null
}

export interface Role {
  code: string
  name: string
  source: string
  permissions: string[]
}

export interface Permission {
  code: string
  name: string
  description: string | null
  source: string | null
}

export interface PolicyRule {
  attr: string
  op: string
  value: (string | number)[]
}

export interface Policy {
  id: string
  name: string
  effect: 'allow' | 'deny'
  enabled: boolean
  role_code: string | null
  permissions: string[]
  condition: { all?: PolicyRule[] | null; any?: PolicyRule[] | null } | null
}

export interface AppUserRow {
  id: string
  email: string | null
  username: string | null
  status: string
  is_superuser: boolean
  last_login_at: string | null
  roles: string[]
}

export interface ApiKey {
  id: string
  name: string
  key_prefix: string
  last_used_at: string | null
  revoked_at: string | null
}

export interface ApiKeyCreated extends ApiKey {
  key: string
}

export interface AuditLog {
  id: number
  action: string
  object_type: string
  actor: string | null
  created_at: string
  after: unknown
}
