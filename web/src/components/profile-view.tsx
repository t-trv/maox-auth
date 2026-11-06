import { Card, PasswordCard, Pill } from '@/components/ui'
import { getMe } from '@/server'

export async function ProfileView() {
  const me = await getMe()
  return (
    <div className="stack narrow-page">
      <h1 className="page-title">Hồ sơ</h1>
      <Card>
        <dl className="kv">
          <dt>Email</dt><dd>{me.email}</dd>
          <dt>Tổ chức</dt><dd>{me.tenants?.map((t) => <Pill key={t.id}>{t.name}</Pill>)}</dd>
        </dl>
      </Card>
      <h2 className="section-title">Đổi mật khẩu</h2>
      <PasswordCard />
    </div>
  )
}
