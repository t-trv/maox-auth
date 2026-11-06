'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState, type ChangeEvent, type ReactNode } from 'react'
import { call } from '@/api'
import { loginAction, signupAction } from '@/actions'
import { ApiError } from '@/api/errors'
import { LOGIN_PATH } from '@/config'
import { useForm } from '@/hooks'
import { Button, ErrorText, Field, Input } from './controls'
import { Card } from './surface'

/** Trang xác thực: một cột ở giữa, chỉ có tên thương hiệu bằng chữ */
function AuthShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="auth">
      <div className="auth-box">
        <div className="brand">Maox</div>
        <h1>{title}</h1>
        <p className="sub">{subtitle}</p>
        {children}
      </div>
    </div>
  )
}

export function LoginPage({ title, home }: { title: string; home: string }) {
  const router = useRouter()
  const [id, setId] = useState('')
  const [pw, setPw] = useState('')
  const f = useForm(async () => {
    const r = await loginAction(id.trim(), pw)
    if (!r.ok) throw new ApiError(r.status, r.code, r.message)
    router.push(home)
    router.refresh()
  })
  return (
    <AuthShell title={title} subtitle="Đăng nhập để tiếp tục">
      <form onSubmit={f.submit} className="form">
        <Field label="Email"><Input value={id} onChange={(e) => setId(e.target.value)} required /></Field>
        <Field label="Mật khẩu"><Input type="password" value={pw} onChange={(e) => setPw(e.target.value)} required /></Field>
        <ErrorText error={f.error} />
        <Button type="submit" block disabled={f.busy}>Đăng nhập</Button>
        <Link href="/signup" className="auth-link">Chưa có tài khoản? <b>Đăng ký</b></Link>
      </form>
    </AuthShell>
  )
}

export function SignupPage({ title }: { title: string }) {
  const router = useRouter()
  const [v, setV] = useState({ email: '', name: '', org: '', password: '' })
  const set = (k: keyof typeof v) => (e: ChangeEvent<HTMLInputElement>) => setV({ ...v, [k]: e.target.value })
  const f = useForm(async () => {
    const r = await signupAction(v)
    if (!r.ok) throw new ApiError(r.status, r.code, r.message)
    router.push(LOGIN_PATH)
  })
  return (
    <AuthShell title={title} subtitle="Tạo tài khoản mới">
      <form onSubmit={f.submit} className="form">
        <Field label="Email"><Input type="email" value={v.email} onChange={set('email')} required /></Field>
        <Field label="Họ tên"><Input value={v.name} onChange={set('name')} /></Field>
        <Field label="Tên tổ chức"><Input value={v.org} onChange={set('org')} required /></Field>
        <Field label="Mật khẩu (≥ 8 ký tự)"><Input type="password" minLength={8} value={v.password} onChange={set('password')} required /></Field>
        <ErrorText error={f.error} />
        <Button type="submit" block disabled={f.busy}>Đăng ký</Button>
        <Link href={LOGIN_PATH} className="auth-link">Đã có tài khoản? <b>Đăng nhập</b></Link>
      </form>
    </AuthShell>
  )
}

function PasswordForm({ onDone }: { onDone: () => void }) {
  const [oldPw, setOld] = useState('')
  const [newPw, setNew] = useState('')
  const f = useForm(async () => {
    await call('POST', '/me/password', { old_password: oldPw, new_password: newPw })
    setOld('')
    setNew('')
    onDone()
  })
  return (
    <form onSubmit={f.submit} className="form">
      <Field label="Mật khẩu hiện tại"><Input type="password" value={oldPw} onChange={(e) => setOld(e.target.value)} required /></Field>
      <Field label="Mật khẩu mới (≥ 8 ký tự)"><Input type="password" minLength={8} value={newPw} onChange={(e) => setNew(e.target.value)} required /></Field>
      <ErrorText error={f.error} />
      <Button type="submit" block disabled={f.busy}>Đổi mật khẩu</Button>
    </form>
  )
}

/** Thẻ "Đổi mật khẩu" ở trang hồ sơ */
export function PasswordCard() {
  const [done, setDone] = useState(false)
  return (
    <Card>
      <div className="narrow">
        <PasswordForm onDone={() => setDone(true)} />
        {done && <p className="ok-text">Đã đổi mật khẩu. Các thiết bị khác đã bị đăng xuất.</p>}
      </div>
    </Card>
  )
}
