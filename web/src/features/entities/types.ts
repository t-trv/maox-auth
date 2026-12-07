export type TreeNode = {
  id: string
  type: string
  name: string
  parent_id: string | null
  inherit: boolean
}

export type AccessRow = {
  id: string
  kind: 'member' | 'invitation'
  who: string | null
  role_code: string
  role_name: string
  inherited: boolean
  source_name: string | null
  is_owner: boolean
  expires_at: string | null
}
