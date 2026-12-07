import { z } from 'zod'

export const createAppSchema = z.object({
  code: z.string().trim().regex(/^[a-z][a-z0-9_]*$/, 'Mã app: chữ thường, số và dấu _, bắt đầu bằng chữ'),
  name: z.string().trim().min(1, 'Nhập tên ứng dụng'),
})

export const apiKeySchema = z.object({ name: z.string().trim().min(1, 'Nhập tên key') })

export const inviteSchema = z.object({
  email: z.string().trim().email('Email không hợp lệ'),
  role: z.string().min(1, 'Chọn vai trò'),
})

export const managerSchema = z.object({ email: z.string().trim().email('Email không hợp lệ') })

export type InviteInput = z.infer<typeof inviteSchema>
export type ManagerInput = z.infer<typeof managerSchema>
export type CreateAppInput = z.infer<typeof createAppSchema>
export type ApiKeyInput = z.infer<typeof apiKeySchema>
