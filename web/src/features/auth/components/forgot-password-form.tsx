'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { LOGIN_PATH } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useForgotPassword, useResetPassword } from '../hooks/use-auth-actions'
import { forgotSchema, OTP_LENGTH, PASSWORD_MIN, resetSchema } from '../schemas'
import { AuthShell } from './auth-shell'

/** Quên mật khẩu: nhập email → nhập mã gửi qua email + mật khẩu mới. */
export function ForgotPasswordForm() {
  const router = useRouter()
  const [email, setEmail] = useState('')
  const [sent, setSent] = useState(false)
  const [code, setCode] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const forgot = useForgotPassword()
  const reset = useResetPassword()

  const sendCode = async (e?: FormEvent) => {
    e?.preventDefault()
    setError('')
    try {
      await forgot.mutateAsync(parseForm(forgotSchema, { email }))
      setSent(true)
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  const submitReset = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await reset.mutateAsync(parseForm(resetSchema, { email, code, new_password: password }))
      router.push(LOGIN_PATH)
    } catch (err) {
      setError(errorMessage(err))
    }
  }

  if (!sent) {
    return (
      <AuthShell title="Quên mật khẩu" subtitle="Nhập email để nhận mã đặt lại mật khẩu">
        <form onSubmit={sendCode} className="form">
          <Field label="Email"><Input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" required /></Field>
          <ErrorText error={error} />
          <Button type="submit" block disabled={forgot.isPending}>Gửi mã</Button>
          <Link href={LOGIN_PATH} className="auth-link"><b>Quay lại đăng nhập</b></Link>
        </form>
      </AuthShell>
    )
  }
  return (
    <AuthShell title="Đặt lại mật khẩu" subtitle={`Nếu email ${email} có tài khoản, mã ${OTP_LENGTH} số đã được gửi tới đó`}>
      <form onSubmit={submitReset} className="form">
        <Field label="Mã xác nhận">
          <Input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={OTP_LENGTH} required />
        </Field>
        <Field label={`Mật khẩu mới (≥ ${PASSWORD_MIN} ký tự)`}>
          <Input type="password" minLength={PASSWORD_MIN} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" required />
        </Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={reset.isPending}>Đặt lại mật khẩu</Button>
        <Button variant="secondary" block onClick={() => sendCode()} disabled={forgot.isPending}>Gửi lại mã</Button>
      </form>
    </AuthShell>
  )
}
