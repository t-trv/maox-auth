'use client'

import Link from 'next/link'
import { useState, type ChangeEvent, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { LOGIN_PATH } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useSignup } from '../hooks/use-auth-actions'
import { PASSWORD_MIN, signupSchema } from '../schemas'
import { AuthShell } from './auth-shell'

export function SignupForm({ title }: { title: string }) {
  const [v, setV] = useState({ email: '', name: '', org: '', password: '' })
  const [error, setError] = useState('')
  const { run, isPending } = useSignup()
  const set = (k: keyof typeof v) => (e: ChangeEvent<HTMLInputElement>) => setV({ ...v, [k]: e.target.value })
  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await run(parseForm(signupSchema, v))
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  return (
    <AuthShell title={title} subtitle="Tạo tài khoản mới">
      <form onSubmit={submit} className="form">
        <Field label="Email"><Input type="email" value={v.email} onChange={set('email')} required /></Field>
        <Field label="Họ tên"><Input value={v.name} onChange={set('name')} /></Field>
        <Field label="Tên tổ chức"><Input value={v.org} onChange={set('org')} required /></Field>
        <Field label={`Mật khẩu (≥ ${PASSWORD_MIN} ký tự)`}><Input type="password" minLength={PASSWORD_MIN} value={v.password} onChange={set('password')} autoComplete="new-password" required /></Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={isPending}>Đăng ký</Button>
        <Link href={LOGIN_PATH} className="auth-link">Đã có tài khoản? <b>Đăng nhập</b></Link>
      </form>
    </AuthShell>
  )
}
