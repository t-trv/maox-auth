import { z } from 'zod'

const CODE = /^[a-z][a-z0-9_]*$/
const code = (label: string) => z.string().trim().regex(CODE, `${label}: chữ thường, số và dấu _, bắt đầu bằng chữ`)
const csv = (s: string) => s.split(',').map((x) => x.trim()).filter(Boolean)

/** Form "Thêm loại": ô nhập dạng chuỗi → payload API (cha phân tách bằng dấu phẩy, thuộc tính `mã:Nhãn`). */
export const typeSchema = z.object({
  code: code('Mã loại'),
  name: z.string().trim().min(1, 'Nhập tên loại'),
  is_container: z.boolean(),
  parents: z.string(),
  attrs: z.string(),
}).transform((v) => ({
  code: v.code,
  name: v.name,
  is_container: v.is_container,
  allowed_parent_types: csv(v.parents).length ? csv(v.parents) : null,
  attr_schema: csv(v.attrs).map((s) => {
    const [key, ...label] = s.split(':')
    return { key: key.trim(), label: label.join(':').trim() || key.trim() }
  }),
}))

export const permissionSchema = z.object({
  type_code: code('Loại'),
  action: code('Hành động'),
  name: z.string().trim().min(1, 'Nhập tên hiển thị'),
  description: z.string().trim(),
}).transform((v) => ({ ...v, description: v.description || null }))

export const roleSchema = z.object({
  code: code('Mã vai trò'),
  name: z.string().trim().min(1, 'Nhập tên vai trò'),
  level: z.string().trim().regex(/^\d{1,4}$/, 'Cấp bậc là số nguyên từ 0 đến 1000').refine((s) => Number(s) <= 1000, 'Cấp bậc tối đa 1000'),
}).transform((v) => ({ ...v, level: Number(v.level) }))

/** Form "Thêm chính sách": giờ và IP gộp thành điều kiện `all`. */
export const policySchema = z.object({
  name: z.string().trim().min(1, 'Nhập tên chính sách'),
  effect: z.enum(['allow', 'deny']),
  role_code: z.string(),
  from: z.string(),
  to: z.string(),
  ips: z.string(),
}).refine((v) => !!v.from === !!v.to, { message: 'Nhập đủ cả giờ từ và giờ đến' })
  .transform((v) => {
    const all = [
      ...(v.from && v.to ? [{ attr: 'time' as const, op: 'between' as const, value: [v.from, v.to] }] : []),
      ...(csv(v.ips).length ? [{ attr: 'ip' as const, op: 'in' as const, value: csv(v.ips) }] : []),
    ]
    return { name: v.name, effect: v.effect, role_code: v.role_code || null, condition: all.length ? { all } : null }
  })

export type TypeInput = z.output<typeof typeSchema>
export type PermissionInput = z.output<typeof permissionSchema>
export type RoleInput = z.infer<typeof roleSchema>
export type PolicyInput = z.output<typeof policySchema>
