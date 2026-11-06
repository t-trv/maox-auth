import { authMiddleware } from '@/server/middleware'

export const middleware = authMiddleware

export const config = { matcher: ['/((?!_next/static|_next/image|favicon.ico|manifest.webmanifest|pwa-icon).*)'] }
