import { api } from '@/lib'
import type { LoginInput, PasswordInput, SignupInput } from './schemas'
import type { Me } from './types'

export const getMe = () => api<Me>('GET', '/me')
export const login = (body: LoginInput) => api('POST', '/auth/login', body)
export const signup = (body: SignupInput) => api('POST', '/auth/signup', body)
export const logout = () => api('POST', '/auth/logout')
export const changePassword = (body: PasswordInput) => api('POST', '/me/password', body)
