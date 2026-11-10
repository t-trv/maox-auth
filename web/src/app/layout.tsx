import type { Metadata, Viewport } from 'next'
import { PWA } from '@/config'
import type { ReactNode } from 'react'
import { QueryProvider } from '@/providers'
import '@/styles/tokens.css'
import '@/styles/globals.css'

export const metadata: Metadata = {
  title: PWA.name,
  description: 'Quản trị ứng dụng, vai trò và quyền truy cập',
  icons: { icon: '/pwa-icon/192', apple: '/pwa-icon/180' },
  appleWebApp: { capable: true, title: PWA.shortName, statusBarStyle: 'default' },
}

export const viewport: Viewport = { themeColor: PWA.theme, viewportFit: 'cover' }

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="vi">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Lexend:wght@500;600;700&display=swap" />
      </head>
      <body><QueryProvider>{children}</QueryProvider></body>
    </html>
  )
}
