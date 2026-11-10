import Link from 'next/link'
import type { ReactNode } from 'react'

/** Danh sách dòng liền khối, ngăn bằng đường kẻ; `grid` tách thành các thẻ riêng xếp lưới. */
export const List = ({ grid, children }: { grid?: boolean; children: ReactNode }) => (
  <ul className={`list ${grid ? 'list-grid' : ''}`}>{children}</ul>
)

/** Tối đa 3 dòng: tiêu đề, dòng phụ, `meta` (trạng thái/giá trị chính). Bấm vào dòng: `href` hoặc `onClick`; hành động phụ vào `actions` (nút ⋮). */
export function ListRow({ leading, title, sub, meta, href, onClick, danger, actions }: {
  leading?: ReactNode; title: string; sub?: string; meta?: ReactNode; href?: string; onClick?: () => void; danger?: boolean; actions?: ReactNode
}) {
  const body = (
    <>
      {leading}
      <span className="row-text"><b>{title}</b>{sub && <small>{sub}</small>}</span>
      {meta && <span className="row-meta">{meta}</span>}
    </>
  )
  return (
    <li className={`row ${href || onClick ? 'clickable' : ''} ${danger ? 'danger' : ''}`}>
      {href ? <Link href={href} className="row-main">{body}</Link>
        : onClick ? <button type="button" className="row-main" onClick={onClick}>{body}</button>
        : <div className="row-main">{body}</div>}
      {actions && <span className="row-actions">{actions}</span>}
    </li>
  )
}
