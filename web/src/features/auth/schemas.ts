import { z } from 'zod'

export const PASSWORD_MIN = 8

export const loginSchema = z.object({
  login: z.string().trim().min(1, 'Nhập email'),
  password: z.string().min(1, 'Nhập mật khẩu'),
})

export const signupSchema = z.object({
  email: z.string().trim().email('Email không hợp lệ'),
  name: z.string().trim(),
  org: z.string().trim().min(1, 'Nhập tên tổ chức'),
  password: z.string().min(PASSWORD_MIN, `Mật khẩu tối thiểu ${PASSWORD_MIN} ký tự`),
})

export const passwordSchema = z.object({
  old_password: z.string().min(1, 'Nhập mật khẩu hiện tại'),
  new_password: z.string().min(PASSWORD_MIN, `Mật khẩu mới tối thiểu ${PASSWORD_MIN} ký tự`),
})

export type LoginInput = z.infer<typeof loginSchema>
export type SignupInput = z.infer<typeof signupSchema>
export type PasswordInput = z.infer<typeof passwordSchema>
