'use client'

import { Bell } from 'lucide-react'
import Link from 'next/link'
import { Avatar } from '@/components/ui'
import { ICON_STROKE, ME_PATH } from '@/config'
import { displayName } from '@/lib'
import { useCurrentUser } from '../hooks/use-current-user'

/** Góc phải header: thông báo (chưa làm) + ảnh đại diện, bấm vào mở trang tài khoản. */
export function HeaderUser() {
  const { data: me } = useCurrentUser()
  const name = me ? displayName(me) : ''
  return (
    <>
      <button type="button" className="icon-btn" aria-label="Thông báo (sắp có)" title="Thông báo (sắp có)" aria-disabled="true">
        <Bell size={20} strokeWidth={ICON_STROKE} aria-hidden />
      </button>
      <Link href={ME_PATH} className="head-avatar" aria-label={`Tài khoản: ${name}`}>
        <Avatar name={name} src={me?.avatar_url} />
      </Link>
    </>
  )
}
