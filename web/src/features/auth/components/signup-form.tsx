'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState, type ChangeEvent, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { LOGIN_PATH } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useSignup } from '../hooks/use-auth-actions'
import { PASSWORD_MIN, signupSchema } from '../schemas'
import { AuthShell } from './auth-shell'
import { OtpStep } from './otp-step'

export function SignupForm({ title }: { title: string }) {
  const [v, setV] = useState({ email: '', name: '', org: '', password: '', password_confirm: '' })
  const [error, setError] = useState('')
  const [verifying, setVerifying] = useState('')
  const router = useRouter()
  const { mutateAsync, isPending } = useSignup()
  const set = (k: keyof typeof v) => (e: ChangeEvent<HTMLInputElement>) => setV({ ...v, [k]: e.target.value })
  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      const input = parseForm(signupSchema, v)
      await mutateAsync(input)
      setVerifying(input.email)
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  if (verifying) return <OtpStep email={verifying} onVerified={() => router.push(LOGIN_PATH)} />
  return (
    <AuthShell title={title} subtitle="Tạo tài khoản mới">
      <form onSubmit={submit} className="form">
        <Field label="Họ và tên"><Input value={v.name} onChange={set('name')} autoComplete="name" maxLength={200} required /></Field>
        <Field label="Email"><Input type="email" value={v.email} onChange={set('email')} required /></Field>
        <Field label="Tên tổ chức"><Input value={v.org} onChange={set('org')} required /></Field>
        <Field label={`Mật khẩu (≥ ${PASSWORD_MIN} ký tự)`}><Input type="password" minLength={PASSWORD_MIN} value={v.password} onChange={set('password')} autoComplete="new-password" required /></Field>
        <Field label="Nhập lại mật khẩu"><Input type="password" minLength={PASSWORD_MIN} value={v.password_confirm} onChange={set('password_confirm')} autoComplete="new-password" required /></Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={isPending}>Đăng ký</Button>
        <Link href={LOGIN_PATH} className="auth-link">Đã có tài khoản? <b>Đăng nhập</b></Link>
      </form>
    </AuthShell>
  )
}
