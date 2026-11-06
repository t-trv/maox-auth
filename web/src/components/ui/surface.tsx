import type { ReactNode } from 'react'
import type { Tone } from '@/types'
import { initials } from '@/utils'

export const Card = ({ flush, children }: { flush?: boolean; children: ReactNode }) => <div className={`card ${flush ? 'card-flush' : ''}`}>{children}</div>

export const Empty = ({ children }: { children: ReactNode }) => <p className="empty">{children}</p>

export const Pill = ({ tone = 'gray', children }: { tone?: Tone; children: ReactNode }) => <span className={`pill ${tone === 'gray' ? '' : tone}`}>{children}</span>

export const Avatar = ({ name }: { name: string }) => <span className="avatar">{initials(name)}</span>
