'use client'

import { call } from '@/api'
import { Drawer, Field, Input } from '@/components/ui'
import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { HOME_PATH } from '@/config'

/** Panel tạo ứng dụng; mở bằng ?new=1, đóng thì bỏ tham số. */
export function CreateAppDrawer() {
  const router = useRouter()
  const [v, setV] = useState({ code: '', name: '' })
  return (
    <Drawer title="Tạo ứng dụng" onClose={() => router.replace(HOME_PATH)} onSubmit={() => call('POST', '/apps', v)}>
      <Field label="Mã app (a-z, 0-9, _)"><Input pattern="[a-z][a-z0-9_]*" value={v.code} onChange={(e) => setV({ ...v, code: e.target.value })} required /></Field>
      <Field label="Tên"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
    </Drawer>
  )
}
