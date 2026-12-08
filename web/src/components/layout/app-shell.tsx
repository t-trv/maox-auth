'use client'

import { PanelLeft } from 'lucide-react'
import { usePathname } from 'next/navigation'
import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { ICON_STROKE } from '@/config'
import { useMediaQuery } from '@/hooks'
import { SideNav } from './side-nav'

const DESKTOP = '(min-width: 1024px)'
const COLLAPSED_KEY = 'maox_sidebar_collapsed'

/** Ô trên header mà `PageHeader` của từng trang gắn nội dung vào (nút quay lại, tên trang, nút hành động). */
const HeaderSlot = createContext<HTMLElement | null>(null)
export const useHeaderSlot = () => useContext(HeaderSlot)

/**
 * Khung sau đăng nhập: header dính trên cùng (nút sidebar · tên trang · `headerEnd`) + sidebar + nội dung.
 * Mobile: sidebar là ngăn kéo trượt từ trái, đóng khi chuyển trang, bấm nền hoặc Esc. Desktop: sidebar cố định, thu gọn được (nhớ lựa chọn).
 */
export function AppShell({ sidebarFooter, sidebarExtra, headerEnd, children }: { sidebarFooter: ReactNode; sidebarExtra?: ReactNode; headerEnd?: ReactNode; children: ReactNode }) {
  const desktop = useMediaQuery(DESKTOP)
  const path = usePathname()
  const [open, setOpen] = useState(false)
  const [collapsed, setCollapsed] = useState(false)
  const [slot, setSlot] = useState<HTMLElement | null>(null)
  const toggleRef = useRef<HTMLButtonElement>(null)
  const drawer = !desktop && open
  const close = () => setOpen(false)

  useEffect(() => { setCollapsed(localStorage.getItem(COLLAPSED_KEY) === '1') }, [])
  useEffect(() => { setOpen(false) }, [path, desktop])
  useEffect(() => {
    if (!drawer) return
    document.querySelector<HTMLElement>('#sidenav a, #sidenav button')?.focus()
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') close() }
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      // Đóng xong (nội dung đã hết inert): trả focus về nút mở nếu focus đang kẹt trong ngăn kéo hoặc rơi về body
      const at = document.activeElement
      if (!at || at === document.body || document.getElementById('sidenav')?.contains(at)) toggleRef.current?.focus()
    }
  }, [drawer])

  const toggle = () => {
    if (!desktop) return setOpen(!open)
    localStorage.setItem(COLLAPSED_KEY, collapsed ? '0' : '1')
    setCollapsed(!collapsed)
  }
  const shown = desktop ? !collapsed : open

  return (
    <div className={`shell ${desktop && collapsed ? 'collapsed' : ''} ${drawer ? 'drawer-open' : ''}`}>
      <SideNav footer={sidebarFooter} extra={sidebarExtra} inert={!desktop && !open} onClose={close} />
      {drawer && <button type="button" className="scrim" aria-label="Đóng thanh bên" tabIndex={-1} onClick={close} />}
      <div className="main-col" inert={drawer}>
        <header className="topbar">
          <button ref={toggleRef} type="button" className="icon-btn" aria-label={shown ? 'Ẩn thanh bên' : 'Hiện thanh bên'} aria-expanded={shown} aria-controls="sidenav" onClick={toggle}>
            <PanelLeft size={20} strokeWidth={ICON_STROKE} aria-hidden />
          </button>
          <div ref={setSlot} className="topbar-slot" />
          {headerEnd && <div className="topbar-end">{headerEnd}</div>}
        </header>
        <main className="main"><HeaderSlot.Provider value={slot}><div className="page">{children}</div></HeaderSlot.Provider></main>
      </div>
    </div>
  )
}
