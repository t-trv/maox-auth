import { redirect } from 'next/navigation'
import { ME_PATH } from '@/config'

/** Địa chỉ cũ của trang tài khoản, giữ để link đã lưu vẫn dùng được. */
export default function Page() {
  redirect(ME_PATH)
}
