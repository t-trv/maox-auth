'use client'

import { Button } from '@/components/ui'

export default function Error({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div className="auth">
      <div className="auth-box">
        <h1>Có lỗi xảy ra</h1>
        <p className="sub">{error.message || 'Vui lòng thử lại.'}</p>
        <Button onClick={reset}>Thử lại</Button>
      </div>
    </div>
  )
}
