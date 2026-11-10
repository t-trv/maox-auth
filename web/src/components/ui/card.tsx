import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'
import { ICON_STROKE } from '@/config'
import { initials } from '@/lib'
import type { Tone } from '@/types'

export const Card = ({ children }: { children: ReactNode }) => <div className="card">{children}</div>

export const Empty = ({ children }: { children: ReactNode }) => <p className="empty">{children}</p>

export const Pill = ({ tone = 'gray', children }: { tone?: Tone; children: ReactNode }) => <span className={`pill ${tone === 'gray' ? '' : tone}`}>{children}</span>

/** Vòng tròn đầu dòng: chữ viết tắt của `name`, hoặc `icon` nếu có. */
export const Avatar = ({ name = '', icon: Glyph }: { name?: string; icon?: LucideIcon }) => (
  <span className="avatar" aria-hidden>{Glyph ? <Glyph size={20} strokeWidth={ICON_STROKE} /> : initials(name)}</span>
)
