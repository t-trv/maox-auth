'use client'

import { useState, type FormEvent } from 'react'
import { Button, ErrorText, Field, Input } from '@/components/ui'
import { errorMessage, parseForm } from '@/lib'
import { useResendOtp, useVerifyEmail } from '../hooks/use-auth-actions'
import { codeSchema, OTP_LENGTH } from '../schemas'
import { AuthShell } from './auth-shell'

/** Bước nhập mã 6 số gửi qua email để xác minh tài khoản mới. */
export function OtpStep({ email, onVerified }: { email: string; onVerified: () => void }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const verify = useVerifyEmail()
  const resend = useResendOtp()
  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setNotice('')
    try {
      await verify.mutateAsync({ email, code: parseForm(codeSchema, { code }).code })
      onVerified()
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  const again = async () => {
    setError('')
    try {
      await resend.mutateAsync({ email })
      setNotice('Nếu chưa vượt giới hạn, mã mới đã được gửi tới email của bạn.')
    } catch (err) {
      setError(errorMessage(err))
    }
  }
  return (
    <AuthShell title="Xác minh email" subtitle={`Nhập mã ${OTP_LENGTH} số đã gửi tới ${email}`}>
      <form onSubmit={submit} className="form">
        <Field label="Mã xác minh">
          <Input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" autoComplete="one-time-code" maxLength={OTP_LENGTH} required />
        </Field>
        <ErrorText error={error} />
        {notice && <p className="sub" role="status">{notice}</p>}
        <Button type="submit" block disabled={verify.isPending}>Xác minh</Button>
        <Button variant="secondary" block onClick={again} disabled={resend.isPending}>Gửi lại mã</Button>
      </form>
    </AuthShell>
  )
}
