'use client'

import Link from 'next/link'
import { useState, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { SIGNUP_PATH } from '@/config'
import { errorMessage, parseForm } from '@/lib'
import { useLogin } from '../hooks/use-auth-actions'
import { loginSchema } from '../schemas'
import { AuthShell } from './auth-shell'

export function LoginForm({ title }: { title: string }) {
  const [v, setV] = useState({ login: '', password: '' })
  const [error, setError] = useState('')
  const { run, isPending } = useLogin()
  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await run(parseForm(loginSchema, v))
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  return (
    <AuthShell title={title} subtitle="Đăng nhập để tiếp tục">
      <form onSubmit={submit} className="form">
        <Field label="Email"><Input value={v.login} onChange={(e) => setV({ ...v, login: e.target.value })} autoComplete="username" required /></Field>
        <Field label="Mật khẩu"><Input type="password" value={v.password} onChange={(e) => setV({ ...v, password: e.target.value })} autoComplete="current-password" required /></Field>
        <ErrorText error={error} />
        <Button type="submit" block disabled={isPending}>Đăng nhập</Button>
        <Link href={SIGNUP_PATH} className="auth-link">Chưa có tài khoản? <b>Đăng ký</b></Link>
      </form>
    </AuthShell>
  )
}
