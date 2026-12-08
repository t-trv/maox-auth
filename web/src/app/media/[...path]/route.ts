import type { NextRequest } from 'next/server'
import { env } from '@/lib/env'

type Ctx = { params: Promise<{ path: string[] }> }

/** Ảnh trong MinIO (chỉ có trong mạng Docker) phục vụ ra ngoài ở /media/<key>. Khoá đổi mỗi lần upload nên cache vĩnh viễn được. */
export async function GET(_req: NextRequest, { params }: Ctx) {
  const path = (await params).path
  if (path[0] !== 'avatars' || path.some((s) => s === '..' || s === '.' || s === '')) return new Response(null, { status: 404 })
  const res = await fetch(`${env.MEDIA_URL}/${path.map(encodeURIComponent).join('/')}`).catch(() => null)
  if (!res?.ok) return new Response(null, { status: res?.status === 404 ? 404 : 502 })
  return new Response(res.body, {
    headers: { 'Content-Type': res.headers.get('content-type') ?? 'application/octet-stream', 'Cache-Control': 'public, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff' },
  })
}
