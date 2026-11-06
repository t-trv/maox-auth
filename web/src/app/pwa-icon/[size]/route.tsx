import { ImageResponse } from 'next/og'
import { PWA, PWA_ICON_SIZES } from '@/config'

/** Icon PWA sinh tại chỗ: chữ "M" trắng trên nền đen than (chưa có logo thì chỉ dùng chữ). */
export async function GET(_req: Request, { params }: { params: Promise<{ size: string }> }): Promise<Response> {
  const size = Number((await params).size)
  if (!PWA_ICON_SIZES.some((s) => s === size)) return new Response('Not found', { status: 404 })
  return new ImageResponse(
    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: PWA.iconBg, color: PWA.iconFg, fontSize: size * 0.56, fontWeight: 700 }}>M</div>,
    { width: size, height: size },
  )
}
