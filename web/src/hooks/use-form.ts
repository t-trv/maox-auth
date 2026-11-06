'use client'

import { useState, type FormEvent } from 'react'
import { ApiError } from '@/api/errors'

/** Chạy một hành động async của form: báo lỗi, khoá nút khi đang gửi. */
export function useForm(run: () => Promise<void>) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const submit = async (e: FormEvent): Promise<void> => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await run()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }
  return { error, busy, submit }
}
