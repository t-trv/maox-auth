/** Cấu hình phía server (đọc từ biến môi trường). */
export const API_URL = process.env.API_URL ?? 'http://localhost:8010'
const SESSION = process.env.SESSION_NAME ?? 'maox'
export const COOKIE = { access: `${SESSION}_at`, refresh: `${SESSION}_rt` } as const
export const COOKIE_SECURE = process.env.COOKIE_SECURE === '1'
