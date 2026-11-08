'use client'

import { ChevronLeft, CircleCheck, LoaderCircle, X } from 'lucide-react'
import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Button, ErrorText } from './controls'

type Phase = 'idle' | 'busy' | 'done'

/** Panel trượt từ phải: form tạo mới. Gửi → đang tải → xong → tự đóng. `onSubmit` phải throw khi lỗi. */
export function Drawer({ title, submitLabel = 'Tạo', onClose, onSubmit, children }: {
  title: string; submitLabel?: string; onClose: () => void; onSubmit: () => Promise<unknown>; children: ReactNode
}) {
  const [phase, setPhase] = useState<Phase>('idle')
  const [error, setError] = useState('')
  const [leaving, setLeaving] = useState(false)
  useEffect(() => {
    if (phase !== 'done') return
    const t = setTimeout(() => setLeaving(true), 700)
    return () => clearTimeout(t)
  }, [phase])
  const close = () => { if (phase === 'idle') setLeaving(true) }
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
    <div className={`drawer-backdrop ${leaving ? 'leaving' : ''}`} onClick={close}>
      <aside className={`drawer ${leaving ? 'leaving' : ''}`} role="dialog" aria-label={title} onClick={(e) => e.stopPropagation()} onAnimationEnd={() => { if (leaving) onClose() }}>
        <div className="drawer-head">
          <button type="button" className="icon-btn drawer-back" onClick={close} aria-label="Quay lại"><ChevronLeft size={22} strokeWidth={1.75} /></button>
          <h3>{title}</h3>
          <button type="button" className="icon-btn drawer-close" onClick={close} aria-label="Đóng"><X size={20} strokeWidth={1.75} /></button>
        </div>
        <form className="drawer-body form" onSubmit={submit}>
          {children}
          <ErrorText error={error} />
          <Button type="submit" block disabled={phase !== 'idle'}>
            {phase === 'busy' && <><LoaderCircle size={18} className="spin" />Đang xử lý…</>}
            {phase === 'done' && <><CircleCheck size={18} />Hoàn tất</>}
            {phase === 'idle' && submitLabel}
          </Button>
        </form>
      </aside>
    </div>
  )
}

/** Panel phải chỉ để xem (không form, không nút gửi). */
export function DetailDrawer({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const [leaving, setLeaving] = useState(false)
  return (
    <div className={`drawer-backdrop ${leaving ? 'leaving' : ''}`} onClick={() => setLeaving(true)}>
      <aside className={`drawer ${leaving ? 'leaving' : ''}`} role="dialog" aria-label={title} onClick={(e) => e.stopPropagation()} onAnimationEnd={() => { if (leaving) onClose() }}>
        <div className="drawer-head">
          <button type="button" className="icon-btn drawer-back" onClick={() => setLeaving(true)} aria-label="Quay lại"><ChevronLeft size={22} strokeWidth={1.75} /></button>
          <h3>{title}</h3>
          <button type="button" className="icon-btn drawer-close" onClick={() => setLeaving(true)} aria-label="Đóng"><X size={20} strokeWidth={1.75} /></button>
        </div>
        <div className="drawer-body stack">{children}</div>
      </aside>
    </div>
  )
}
