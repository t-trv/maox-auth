import { z } from 'zod'

export const PASSWORD_MIN = 8

export const loginSchema = z.object({
  login: z.string().trim().min(1, 'Nhập email'),
  password: z.string().min(1, 'Nhập mật khẩu'),
})

export const signupSchema = z.object({
  email: z.string().trim().email('Email không hợp lệ'),
  name: z.string().trim().min(1, 'Nhập họ và tên'),
  org: z.string().trim().min(1, 'Nhập tên tổ chức'),
  password: z.string().min(PASSWORD_MIN, `Mật khẩu tối thiểu ${PASSWORD_MIN} ký tự`),
  password_confirm: z.string(),
}).refine((v) => v.password === v.password_confirm, { path: ['password_confirm'], message: 'Mật khẩu nhập lại không khớp' })

export const passwordSchema = z.object({
  old_password: z.string().min(1, 'Nhập mật khẩu hiện tại'),
  new_password: z.string().min(PASSWORD_MIN, `Mật khẩu mới tối thiểu ${PASSWORD_MIN} ký tự`),
})

export const OTP_LENGTH = 6
const code = z.string().trim().regex(/^\d{6}$/, `Nhập mã ${OTP_LENGTH} số`)

export const codeSchema = z.object({ code })

export const forgotSchema = z.object({ email: z.string().trim().email('Email không hợp lệ') })

export const checkCodeSchema = z.object({ email: z.string().trim().email('Email không hợp lệ'), code })

export const resetSchema = z.object({
  email: z.string().trim().email('Email không hợp lệ'),
  code,
  new_password: z.string().min(PASSWORD_MIN, `Mật khẩu mới tối thiểu ${PASSWORD_MIN} ký tự`),
  new_password_confirm: z.string(),
}).refine((v) => v.new_password === v.new_password_confirm, { path: ['new_password_confirm'], message: 'Mật khẩu nhập lại không khớp' })

export type LoginInput = z.infer<typeof loginSchema>
export type SignupInput = z.infer<typeof signupSchema>
export type PasswordInput = z.infer<typeof passwordSchema>
export type ResetInput = z.infer<typeof resetSchema>
