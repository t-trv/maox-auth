import { api } from '@/lib'
import type { LoginInput, PasswordInput, ResetInput, SignupInput } from './schemas'
import type { Me } from './types'

export const getMe = () => api<Me>('GET', '/me')
export const login = (body: LoginInput) => api('POST', '/auth/login', body)
export const signup = (body: SignupInput) => api('POST', '/auth/signup', body)
export const logout = () => api('POST', '/auth/logout')
export const setAvatar = (image: Blob) => api<Me>('PUT', '/me/avatar', image)
export const removeAvatar = () => api('DELETE', '/me/avatar')
export const changePassword = (body: PasswordInput) => api('POST', '/me/password', body)
export const verifyEmail = (body: { email: string; code: string }) => api('POST', '/auth/verify-email', body)
export const resendOtp = (body: { email: string }) => api('POST', '/auth/resend-otp', body)
export const forgotPassword = (body: { email: string }) => api('POST', '/auth/forgot-password', body)
export const checkResetCode = (body: { email: string; code: string }) => api('POST', '/auth/check-reset-code', body)
export const resetPassword = ({ new_password_confirm: _, ...body }: ResetInput) => api('POST', '/auth/reset-password', body)
