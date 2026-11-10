'use client'

import { CircleCheck, LoaderCircle, X } from 'lucide-react'
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Button, IconButton } from './button'
import { ErrorText } from './form'

const DONE_DELAY_MS = 700

/** Khung chung: bottom sheet trên mobile, panel phải trên desktop. Esc / bấm nền / nút X để đóng; khoá cuộn nền. */
function Sheet({ title, leaving, onDismiss, onGone, children }: { title: string; leaving: boolean; onDismiss: () => void; onGone: () => void; children: ReactNode }) {
  const ref = useRef<HTMLElement>(null)
  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null
    const { overflow, paddingRight } = document.body.style
    const scrollbar = window.innerWidth - document.documentElement.clientWidth
    document.body.style.overflow = 'hidden'
    if (scrollbar > 0) document.body.style.paddingRight = `${scrollbar}px`
    ref.current?.focus({ preventScroll: true })
    return () => { document.body.style.overflow = overflow; document.body.style.paddingRight = paddingRight; opener?.focus?.() }
  }, [])
  return (
    <div className={`sheet-backdrop ${leaving ? 'leaving' : ''}`} onClick={onDismiss}>
      <aside ref={ref} tabIndex={-1} className={`sheet ${leaving ? 'leaving' : ''}`} role="dialog" aria-modal="true" aria-label={title}
        onClick={(e) => e.stopPropagation()} onKeyDown={(e) => { if (e.key === 'Escape') onDismiss() }} onAnimationEnd={(e) => { if (leaving && e.target === e.currentTarget) onGone() }}>
        <div className="sheet-head">
          <h3>{title}</h3>
          <IconButton icon={X} label="Đóng" soft onClick={onDismiss} />
        </div>
        {children}
      </aside>
    </div>
  )
}

type Phase = 'idle' | 'busy' | 'done'

/** Form tạo/sửa. Gửi → đang xử lý → hoàn tất → tự đóng. `onSubmit` phải throw khi lỗi (lỗi hiện trong sheet, sheet giữ nguyên). */
export function Drawer({ title, submitLabel = 'Tạo', onClose, onSubmit, children }: {
  title: string; submitLabel?: string; onClose: () => void; onSubmit: () => Promise<unknown>; children: ReactNode
}) {
  const [phase, setPhase] = useState<Phase>('idle')
  const [error, setError] = useState('')
  const [leaving, setLeaving] = useState(false)
  useEffect(() => {
    if (phase !== 'done') return
    const t = setTimeout(() => setLeaving(true), DONE_DELAY_MS)
    return () => clearTimeout(t)
  }, [phase])
  const submit = async (e: FormEvent): Promise<void> => {
    e.preventDefault()
    setError('')
    setPhase('busy')
    try {
      await onSubmit()
      setPhase('done')
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
      setPhase('idle')
    }
  }
  return (
    <Sheet title={title} leaving={leaving} onDismiss={() => { if (phase === 'idle') setLeaving(true) }} onGone={onClose}>
      <form className="form" onSubmit={submit}>
        {children}
        <ErrorText error={error} />
        <Button type="submit" block disabled={phase !== 'idle'}>
          {phase === 'busy' && <><LoaderCircle size={18} className="spin" />Đang xử lý…</>}
          {phase === 'done' && <><CircleCheck size={18} />Hoàn tất</>}
          {phase === 'idle' && submitLabel}
        </Button>
      </form>
    </Sheet>
  )
}

/** Sheet chỉ để xem chi tiết (không form). */
export function DetailDrawer({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const [leaving, setLeaving] = useState(false)
  return (
    <Sheet title={title} leaving={leaving} onDismiss={() => setLeaving(true)} onGone={onClose}>
      <div className="stack">{children}</div>
    </Sheet>
  )
}
