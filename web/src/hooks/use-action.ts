'use client'

import { useState } from 'react'
import { ApiError } from '@/api/errors'

/** Chạy thao tác trong một leaf client và giữ thông báo lỗi để hiển thị. */
export function useAction() {
  const [error, setError] = useState('')
  const act = async (fn: () => Promise<unknown>): Promise<void> => {
    setError('')
    try {
      await fn()
    } catch (e) {
      setError(e instanceof ApiError ? e.message : String(e))
    }
  }
  return { error, act }
}
