import type { ReactNode } from 'react'
import { errorMessage } from '@/lib'
import { Button } from './button'

/** Khung chờ giống hình dạng danh sách dòng. */
export const Loading = ({ rows = 4 }: { rows?: number }) => (
  <div className="list" role="status" aria-label="Đang tải">
    {Array.from({ length: rows }, (_, i) => <div key={i} className="skeleton" />)}
  </div>
)

export const ErrorState = ({ error, onRetry }: { error: unknown; onRetry: () => void }) => (
  <div className="state" role="alert">
    <p className="error-text">{errorMessage(error) || 'Có lỗi xảy ra.'}</p>
    <Button variant="secondary" onClick={onRetry}>Thử lại</Button>
  </div>
)

type Gate = { isPending: boolean; isError: boolean; error: unknown; refetch: () => unknown }

/** Trả về nội dung chờ/lỗi nếu có query chưa sẵn sàng; null nghĩa là mọi query đã có dữ liệu. */
export function queryGate(...queries: Gate[]): ReactNode | null {
  const failed = queries.find((q) => q.isError)
  if (failed) return <ErrorState error={failed.error} onRetry={() => void failed.refetch()} />
  return queries.some((q) => q.isPending) ? <Loading /> : null
}
