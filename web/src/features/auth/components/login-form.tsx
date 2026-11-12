'use client'

import Link from 'next/link'
import { useState, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { FORGOT_PATH, SIGNUP_PATH } from '@/config'
import { ApiError, errorMessage, parseForm } from '@/lib'
import { useLogin } from '../hooks/use-auth-actions'
import { loginSchema } from '../schemas'
import { AuthShell } from './auth-shell'
import { OtpStep } from './otp-step'

export function LoginForm({ title }: { title: string }) {
  const [v, setV] = useState({ login: '', password: '' })
  const [error, setError] = useState('')
  const [verifying, setVerifying] = useState('')
  const { run, isPending } = useLogin()
  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await run(parseForm(loginSchema, v))
    } catch (err) {
      if (err instanceof ApiError && err.code === 'EMAIL_NOT_VERIFIED') setVerifying(v.login.trim())
      else setError(errorMessage(err))
    }
  }
  if (verifying) return <OtpStep email={verifying} onVerified={() => setVerifying('')} />
  return (
    <AuthShell title={title} subtitle="Đăng nhập để tiếp tục">
      <form onSubmit={submit} className="form">
        <Field label="Email"><Input value={v.login} onChange={(e) => setV({ ...v, login: e.target.value })} autoComplete="username" required /></Field>
        <Field label="Mật khẩu"><Input type="password" value={v.password} onChange={(e) => setV({ ...v, password: e.target.value })} autoComplete="current-password" required /></Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={isPending}>Đăng nhập</Button>
        <Link href={FORGOT_PATH} className="auth-link">Quên mật khẩu?</Link>
        <Link href={SIGNUP_PATH} className="auth-link">Chưa có tài khoản? <b>Đăng ký</b></Link>
      </form>
    </AuthShell>
  )
}
