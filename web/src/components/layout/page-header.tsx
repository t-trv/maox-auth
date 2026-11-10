import { ChevronLeft } from 'lucide-react'
import Link from 'next/link'
import type { ReactNode } from 'react'
import { ICON_STROKE } from '@/config'

/** Đầu trang dính trên cùng: (nút quay lại) + tiêu đề + khe hành động. */
export function PageHeader({ title, back, actions }: { title: string; back?: string; actions?: ReactNode }) {
  return (
    <header className="page-head">
      {back && <Link href={back} className="icon-btn" aria-label="Quay lại"><ChevronLeft size={22} strokeWidth={ICON_STROKE} /></Link>}
      <h1>{title}</h1>
      {actions && <div className="head-actions">{actions}</div>}
    </header>
  )
}
