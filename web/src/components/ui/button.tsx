import type { LucideIcon } from 'lucide-react'
import Link from 'next/link'
import type { ComponentProps } from 'react'
import { ICON_STROKE } from '@/config'

type Variant = 'primary' | 'secondary' | 'danger'
const VARIANT_CLASS: Record<Variant, string> = { primary: '', secondary: 'btn-secondary', danger: 'btn-danger' }

export function Button({ variant = 'primary', block, className = '', type = 'button', ...rest }: ComponentProps<'button'> & { variant?: Variant; block?: boolean }) {
  return <button type={type} className={`btn ${VARIANT_CLASS[variant]} ${block ? 'btn-block' : ''} ${className}`} {...rest} />
}

/** Nút tròn chỉ có icon; `label` bắt buộc để đọc được bằng trình đọc màn hình. */
export function IconButton({ icon: Glyph, label, soft, type = 'button', ...rest }: ComponentProps<'button'> & { icon: LucideIcon; label: string; soft?: boolean }) {
  return <button type={type} className={`icon-btn ${soft ? 'soft' : ''}`} aria-label={label} {...rest}><Glyph size={20} strokeWidth={ICON_STROKE} /></button>
}

/** Hành động chính của trang: mobile chỉ hiện dấu +, từ tablet hiện kèm chữ. Là liên kết nếu có `href`. */
export function AddButton({ label, href, onClick, Glyph }: { label: string; href?: string; onClick?: () => void; Glyph: LucideIcon }) {
  const body = <><Glyph size={18} strokeWidth={ICON_STROKE} aria-hidden /><span>{label}</span></>
  return href
    ? <Link href={href} className="btn btn-add" aria-label={label}>{body}</Link>
    : <button type="button" className="btn btn-add" aria-label={label} onClick={onClick}>{body}</button>
}
