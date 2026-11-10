import Link from 'next/link'
import { HOME_PATH } from '@/config'

export default function NotFound() {
  return (
    <div className="auth">
      <div className="auth-box">
        <h1>Không tìm thấy trang</h1>
        <p className="sub">Đường dẫn không tồn tại hoặc đã bị xoá.</p>
        <Link href={HOME_PATH} className="btn">Về trang chính</Link>
      </div>
    </div>
  )
}
