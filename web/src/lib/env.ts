import { z } from 'zod'

/** Cấu hình phía server. Phải đọc từng `process.env.X` (không truyền cả object) để middleware (edge) được thay giá trị lúc build. */
const schema = z.object({
  API_URL: z.string().url(),
  SESSION_NAME: z.string().min(1),
  COOKIE_SECURE: z.enum(['0', '1']),
  MEDIA_URL: z.string().url(),
})

export const env = schema.parse({
  API_URL: process.env.WEB_API_URL ?? 'http://localhost:8010',
  SESSION_NAME: process.env.WEB_SESSION_NAME ?? 'maox_core',
  COOKIE_SECURE: process.env.WEB_COOKIE_SECURE === '1' ? '1' : '0',
  MEDIA_URL: process.env.WEB_MEDIA_URL ?? 'http://localhost:9000/maox-auth',
})

export const COOKIE = { access: `${env.SESSION_NAME}_at`, refresh: `${env.SESSION_NAME}_rt` } as const
