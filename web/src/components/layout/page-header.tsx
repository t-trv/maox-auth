'use client'

import { ChevronRight } from 'lucide-react'
import type { ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { ICON_STROKE } from '@/config'
import { useHeaderSlot } from './app-shell'

/**
 * Tên trang. Mobile: chỉ hiện nhỏ trên header (kèm `actions`). Desktop: header là đường dẫn nhỏ (`title › sub`),
 * còn tiêu đề lớn + `actions` nằm đầu nội dung. `h1` luôn ở nội dung (mobile ẩn bằng mắt, trình đọc màn hình vẫn đọc).
 */
export function PageHeader({ title, sub, actions }: { title: string; sub?: string; actions?: ReactNode }) {
  const slot = useHeaderSlot()
  return (
    <>
      {slot && createPortal(
        <>
          <div className="topbar-title">
            <span>{title}</span>
            {sub && <><ChevronRight size={16} strokeWidth={ICON_STROKE} aria-hidden /><span className="topbar-sub">{sub}</span></>}
          </div>
          {actions && <div className="head-actions">{actions}</div>}
        </>,
        slot,
      )}
      <div className="page-title">
        <h1>{title}</h1>
        {actions && <div className="head-actions">{actions}</div>}
      </div>
    </>
  )
}
