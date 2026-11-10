import type { ReactNode } from 'react'

/** Trang xác thực: một cột ở giữa, chỉ có tên thương hiệu bằng chữ */
export function AuthShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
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
