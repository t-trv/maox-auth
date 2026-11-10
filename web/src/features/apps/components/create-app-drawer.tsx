'use client'

import { useRouter } from 'next/navigation'
import { useState } from 'react'
import { Drawer, Field, Input } from '@/components/ui'
import { HOME_PATH } from '@/config'
import { parseForm } from '@/lib'
import { useCreateApp } from '../hooks/use-apps'
import { createAppSchema } from '../schemas'

/** Panel tạo ứng dụng; mở bằng ?new=1, đóng thì bỏ tham số. */
export function CreateAppDrawer() {
  const router = useRouter()
  const [v, setV] = useState({ code: '', name: '' })
  const create = useCreateApp()
  return (
    <Drawer title="Tạo ứng dụng" onClose={() => router.replace(HOME_PATH)} onSubmit={() => create.mutateAsync(parseForm(createAppSchema, v))}>
      <Field label="Mã app (a-z, 0-9, _)"><Input pattern="[a-z][a-z0-9_]*" value={v.code} onChange={(e) => setV({ ...v, code: e.target.value })} required /></Field>
      <Field label="Tên"><Input value={v.name} onChange={(e) => setV({ ...v, name: e.target.value })} required /></Field>
    </Drawer>
  )
}
