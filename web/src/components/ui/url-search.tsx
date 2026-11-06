'use client'

import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { useEffect, useState } from 'react'
import { Icon } from './icon'

const DEBOUNCE_MS = 250

/** Ô tìm kiếm lưu vào URL (?q=…) để Server Component tự lọc dữ liệu. */
export function UrlSearch({ placeholder = 'Tìm kiếm' }: { placeholder?: string }) {
  const router = useRouter()
  const path = usePathname()
  const params = useSearchParams()
  const [value, setValue] = useState(params.get('q') ?? '')
  useEffect(() => {
    const t = setTimeout(() => {
      const next = new URLSearchParams(params)
      if (value) next.set('q', value)
      else next.delete('q')
      if (next.toString() !== params.toString()) router.replace(`${path}${next.size ? `?${next}` : ''}`)
    }, DEBOUNCE_MS)
    return () => clearTimeout(t)
  }, [value, params, path, router])
  return (
    <label className="search">
      <Icon name="search" />
      <input value={value} onChange={(e) => setValue(e.target.value)} placeholder={placeholder} />
    </label>
  )
}
