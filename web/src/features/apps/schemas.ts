import { z } from 'zod'

export const createAppSchema = z.object({
  code: z.string().trim().regex(/^[a-z][a-z0-9_]*$/, 'Mã app: chữ thường, số và dấu _, bắt đầu bằng chữ'),
  name: z.string().trim().min(1, 'Nhập tên ứng dụng'),
})

export const apiKeySchema = z.object({ name: z.string().trim().min(1, 'Nhập tên key') })

export const webhookSchema = z.object({ url: z.string().trim().regex(/^https?:\/\//, 'Địa chỉ phải bắt đầu bằng http:// hoặc https://') })

export type CreateAppInput = z.infer<typeof createAppSchema>
export type ApiKeyInput = z.infer<typeof apiKeySchema>
export type WebhookInput = z.infer<typeof webhookSchema>
