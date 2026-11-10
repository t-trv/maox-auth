'use client'

import { useQueryClient } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { HOME_PATH, LOGIN_PATH } from '@/config'
import { useApiMutation } from '@/hooks'
import { changePassword, login, logout, signup } from '../api'

export function useLogin() {
  const qc = useQueryClient()
  const router = useRouter()
  const m = useApiMutation(login)
  return {
    ...m,
    run: async (...args: Parameters<typeof login>) => {
      await m.mutateAsync(...args)
      qc.clear() // bỏ dữ liệu của phiên trước
      router.push(HOME_PATH)
    },
  }
}

export function useSignup() {
  const router = useRouter()
  const m = useApiMutation(signup)
  return { ...m, run: async (...args: Parameters<typeof signup>) => { await m.mutateAsync(...args); router.push(LOGIN_PATH) } }
}

export function useLogout() {
  const qc = useQueryClient()
  const router = useRouter()
  const m = useApiMutation(logout)
  return async () => {
    await m.mutateAsync().catch(() => undefined)
    qc.clear()
    router.push(LOGIN_PATH)
  }
}

export const useChangePassword = () => useApiMutation(changePassword)
