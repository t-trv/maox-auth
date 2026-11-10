'use client'

import { EllipsisVertical } from 'lucide-react'
import { useEffect, useState, type CSSProperties, type MouseEvent } from 'react'
import type { RowAction } from '@/types'
import { IconButton } from './button'

/** Cột hành động của bảng: nút ⋮ → dropdown ngay dưới nút. Lỗi của hành động do nơi gọi tự báo. */
export function RowActions({ title, actions }: { title: string; actions: RowAction[] }) {
  const [pos, setPos] = useState<{ top: number; right: number } | null>(null)
  const [leaving, setLeaving] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => {
    if (!error) return
    const t = setTimeout(() => setError(''), 5000)
    return () => clearTimeout(t)
  }, [error])
  const shown = actions.filter((a) => !a.hidden)
  if (!shown.length) return null
  const open = (e: MouseEvent<HTMLButtonElement>) => {
    const r = e.currentTarget.getBoundingClientRect()
    setPos({ top: r.bottom + 4, right: window.innerWidth - r.right })
  }
  return (
    <>
      <IconButton icon={EllipsisVertical} label={`Hành động: ${title}`} aria-haspopup="menu" onClick={open} />
      {pos && (
        <>
          <div className={`dropdown-backdrop ${leaving ? 'leaving' : ''}`} onClick={() => setLeaving(true)} />
          <div className={`dropdown ${leaving ? 'leaving' : ''}`} role="menu" style={{ '--dd-top': `${pos.top}px`, '--dd-right': `${pos.right}px` } as CSSProperties} onAnimationEnd={() => { if (leaving) { setPos(null); setLeaving(false) } }}>
            <p className="sheet-title">{title}</p>
            {shown.map((a) => (
              <button key={a.label} type="button" role="menuitem" className={`action-item ${a.danger ? 'danger' : ''}`}
                onClick={() => { setLeaving(true); if (a.confirm && !window.confirm(a.confirm)) return; void Promise.resolve(a.run()).catch((e: unknown) => setError(e instanceof Error ? e.message : String(e))) }}>{a.label}</button>
            ))}
          </div>
        </>
      )}
      {error && <p className="toast" role="alert">{error}</p>}
    </>
  )
}
