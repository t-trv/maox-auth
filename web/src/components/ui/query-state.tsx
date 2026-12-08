import type { ReactNode } from 'react'
import { errorMessage } from '@/lib'
import { Button } from './button'

/** Một thanh xám nhấp nháy; `w` là bề rộng (vd '40%'). */
const Skel = ({ w, className = '' }: { w?: string; className?: string }) => <span className={`skel ${className}`} style={w ? { width: w } : undefined} />

/** Vạch thay cho một dòng chữ: đặt bên trong đúng thẻ chữ thật (h2, b, small…) nên cao đúng bằng dòng chữ đó. */
const SkelText = ({ w }: { w: string }) => <span className="skel skel-t" style={{ width: w }}>&nbsp;</span>

/** Khung chờ giống hình dạng danh sách dòng (ô vuông + hai dòng chữ); `grid`: từng dòng là một thẻ rời như `<List grid>`. */
export const Loading = ({ rows = 4, grid = false }: { rows?: number; grid?: boolean }) => (
  <div className={`list ${grid ? 'list-grid' : ''}`} role="status" aria-label="Đang tải">
    {Array.from({ length: rows }, (_, i) => (
      <div key={i} className="skel-row" aria-hidden>
        <Skel /><span className="skel-lines"><Skel w={`${60 - (i % 3) * 12}%`} /><Skel w="35%" /></span>
      </div>
    ))}
  </div>
)

/** Khung chờ cho hàng thẻ số liệu (`.stats`); `sub`: vị trí các thẻ có dòng chú thích nhỏ dưới con số. */
export const StatsSkeleton = ({ n = 4, sub = [] }: { n?: number; sub?: number[] }) => (
  <div className="stats" role="status" aria-label="Đang tải số liệu">
    {Array.from({ length: n }, (_, i) => (
      <div key={i} className="stat" aria-hidden>
        <span><SkelText w="50%" /></span><b><SkelText w="2.5ch" /></b>{sub.includes(i) && <small><SkelText w="60%" /></small>}
      </div>
    ))}
  </div>
)

/** Khung chờ cho `ColumnChart`: cùng cấu trúc (tiêu đề, vùng vẽ, nhãn trục, "Xem dạng bảng") nên cùng chiều cao. */
export const ChartSkeleton = () => (
  <section className="chart-card" role="status" aria-label="Đang tải đồ thị">
    <h2 aria-hidden><SkelText w="55%" /><small><SkelText w="35%" /></small></h2>
    <div className="cols" aria-hidden>
      <div className="cols-y" />
      <Skel className="skel-plot" />
      <div className="cols-x"><span><SkelText w="4ch" /></span><span><SkelText w="4ch" /></span></div>
    </div>
    <div aria-hidden><SkelText w="25%" /></div>
  </section>
)

/** Khung chờ cho `BarList` (thanh ngang theo app). */
export const BarsSkeleton = ({ rows = 1 }: { rows?: number }) => (
  <section className="chart-card" role="status" aria-label="Đang tải đồ thị">
    <h2 aria-hidden><SkelText w="55%" /><small><SkelText w="35%" /></small></h2>
    <div className="hbars" aria-hidden>
      {Array.from({ length: rows }, (_, i) => <div key={i} className="hbar"><span><SkelText w="80%" /></span><span><SkelText w={`${80 - i * 30}%`} /></span></div>)}
    </div>
  </section>
)

export const ErrorState = ({ error, onRetry }: { error: unknown; onRetry: () => void }) => (
  <div className="state" role="alert">
    <p className="error-text">{errorMessage(error) || 'Có lỗi xảy ra.'}</p>
    <Button variant="secondary" onClick={onRetry}>Thử lại</Button>
  </div>
)

type Gate = { isPending: boolean; isError: boolean; error: unknown; refetch: () => unknown }

/** Như `queryGate` nhưng tự chọn khung chờ cho đúng hình dạng trang (vd thẻ số liệu, đồ thị). */
export function queryGateAs(skeleton: ReactNode, ...queries: Gate[]): ReactNode | null {
  const failed = queries.find((q) => q.isError)
  if (failed) return <ErrorState error={failed.error} onRetry={() => void failed.refetch()} />
  return queries.some((q) => q.isPending) ? skeleton : null
}

/** Trả về nội dung chờ/lỗi nếu có query chưa sẵn sàng; null nghĩa là mọi query đã có dữ liệu. */
export const queryGate = (...queries: Gate[]): ReactNode | null => queryGateAs(<Loading />, ...queries)
