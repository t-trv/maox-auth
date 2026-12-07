'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { LOGIN_PATH } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useCheckResetCode, useForgotPassword, useResetPassword } from '../hooks/use-auth-actions'
import { checkCodeSchema, forgotSchema, OTP_LENGTH, PASSWORD_MIN, resetSchema } from '../schemas'
import { AuthShell } from './auth-shell'

type Step = 'email' | 'code' | 'password'

/** Quên mật khẩu, ba màn: email → mã gửi qua email (kiểm xong mới qua bước sau) → mật khẩu mới nhập hai lần. */
export function ForgotPasswordForm() {
  const router = useRouter()
  const [step, setStep] = useState<Step>('email')
  const [email, setEmail] = useState('')
  const [code, setCode] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const forgot = useForgotPassword()
  const check = useCheckResetCode()
  const reset = useResetPassword()

  const run = async (fn: () => Promise<void>) => {
    setError('')
    try { await fn() } catch (err) { setError(errorMessage(err)) }
  }
  const sendCode = (e?: FormEvent) => {
    e?.preventDefault()
    return run(async () => { await forgot.mutateAsync(parseForm(forgotSchema, { email })); setStep('code') })
  }
  const checkCode = (e: FormEvent) => {
    e.preventDefault()
    return run(async () => { await check.mutateAsync(parseForm(checkCodeSchema, { email, code })); setStep('password') })
  }
  const submitReset = (e: FormEvent) => {
    e.preventDefault()
    return run(async () => {
      await reset.mutateAsync(parseForm(resetSchema, { email, code, new_password: password, new_password_confirm: confirm }))
      router.push(LOGIN_PATH)
    })
  }

  if (step === 'email') {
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
  if (step === 'code') {
    return (
      <AuthShell title="Nhập mã xác nhận" subtitle={`Nếu email ${email} có tài khoản, mã ${OTP_LENGTH} số đã được gửi tới đó`}>
        <form onSubmit={checkCode} className="form">
          <Field label="Mã xác nhận">
            <Input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={OTP_LENGTH} required autoFocus />
          </Field>
          <ErrorText error={error} />
          <Button type="submit" block disabled={check.isPending}>Tiếp tục</Button>
          <Button variant="secondary" block onClick={() => sendCode()} disabled={forgot.isPending}>Gửi lại mã</Button>
          <button type="button" className="auth-link" onClick={() => { setStep('email'); setError('') }}><b>Đổi email</b></button>
        </form>
      </AuthShell>
    )
  }
  return (
    <AuthShell title="Đặt mật khẩu mới" subtitle="Mã đã đúng. Nhập mật khẩu mới hai lần">
      <form onSubmit={submitReset} className="form">
        <Field label={`Mật khẩu mới (≥ ${PASSWORD_MIN} ký tự)`}>
          <Input type="password" minLength={PASSWORD_MIN} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" required autoFocus />
        </Field>
        <Field label="Nhập lại mật khẩu mới">
          <Input type="password" minLength={PASSWORD_MIN} value={confirm} onChange={(e) => setConfirm(e.target.value)} autoComplete="new-password" required />
        </Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={reset.isPending}>Đặt lại mật khẩu</Button>
        <button type="button" className="auth-link" onClick={() => { setStep('code'); setError('') }}><b>Quay lại</b></button>
      </form>
    </AuthShell>
  )
}
