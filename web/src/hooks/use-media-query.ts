'use client'

import { useSyncExternalStore } from 'react'

/** Khớp media query (cập nhật khi đổi kích thước). Phía server luôn là false. */
export function useMediaQuery(query: string): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const m = window.matchMedia(query)
      m.addEventListener('change', onChange)
      return () => m.removeEventListener('change', onChange)
    },
    () => window.matchMedia(query).matches,
    () => false,
  )
}
