import type { MetadataRoute } from 'next'
import { PWA } from '@/config'

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: PWA.name,
    short_name: PWA.shortName,
    start_url: PWA.startUrl,
    display: 'standalone',
    background_color: PWA.background,
    theme_color: PWA.theme,
    icons: [192, 512].map((s) => ({ src: `/pwa-icon/${s}`, sizes: `${s}x${s}`, type: 'image/png', purpose: 'any' as const })),
  }
}
