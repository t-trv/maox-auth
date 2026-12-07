'use client'

import { useQueryClient } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { HOME_PATH, LOGIN_PATH } from '@/config'
import { useApiMutation } from '@/hooks'
import { changePassword, checkResetCode, forgotPassword, login, logout, resendOtp, resetPassword, signup, verifyEmail } from '../api'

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

export const useSignup = () => useApiMutation(signup)
export const useVerifyEmail = () => useApiMutation(verifyEmail)
export const useResendOtp = () => useApiMutation(resendOtp)
export const useForgotPassword = () => useApiMutation(forgotPassword)
export const useCheckResetCode = () => useApiMutation(checkResetCode)
export const useResetPassword = () => useApiMutation(resetPassword)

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
