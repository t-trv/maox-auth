'use client'

import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { useEffect, useState } from 'react'
import { Search } from 'lucide-react'
import { ICON_STROKE } from '@/config'
import { useDebounce } from '@/hooks'

const DEBOUNCE_MS = 250

/** Ô tìm kiếm lưu vào URL (?q=…); page đọc `q` rồi truyền xuống view để lọc. */
export function UrlSearch({ placeholder = 'Tìm kiếm' }: { placeholder?: string }) {
  const router = useRouter()
  const path = usePathname()
  const params = useSearchParams()
  const [value, setValue] = useState(params.get('q') ?? '')
  const debounced = useDebounce(value, DEBOUNCE_MS)
  useEffect(() => {
    const next = new URLSearchParams(params)
    if (debounced) next.set('q', debounced)
    else next.delete('q')
    if (next.toString() !== params.toString()) router.replace(`${path}${next.size ? `?${next}` : ''}`)
  }, [debounced, params, path, router])
  return (
    <label className="search">
      <Search size={18} strokeWidth={ICON_STROKE} aria-hidden />
      <input type="search" aria-label={placeholder} value={value} onChange={(e) => setValue(e.target.value)} placeholder={placeholder} />
    </label>
  )
}
