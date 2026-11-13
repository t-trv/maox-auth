import type { ReactNode } from 'react'

/** Khung chung trang xác thực: tên thương hiệu ở góc trên, linh vật phía trên thẻ. */
export function AuthShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="auth">
      <header className="auth-top"><span className="wordmark" role="img" aria-label="Maox" /></header>
      <main className="auth-main">
        <div className="auth-col">
          <div className="auth-art"><img className="auth-mascot" src="/01_cat_artist.png" alt="" /><img className="auth-spark" src="/31_sparkle_decor.png" alt="" /></div>
          <div className="auth-box">
            <h1>{title}</h1>
            <p className="sub">{subtitle}</p>
            {children}
          </div>
        </div>
      </main>
    </div>
  )
}
