import type { ReactNode } from 'react'

/** Template mount lại mỗi lần chuyển trang/tab → nội dung luôn có motion xuất hiện. */
export default function Template({ children }: { children: ReactNode }) {
  return <div className="enter">{children}</div>
}
