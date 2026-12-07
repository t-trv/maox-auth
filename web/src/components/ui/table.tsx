import type { ReactNode } from 'react'

export type Column<T> = { key: string; label: string; render: (row: T) => ReactNode; className?: string }

/** Bảng ở màn rộng, thẻ ở mobile (cột đầu làm tiêu đề thẻ, các cột sau kèm nhãn). Bấm vào dòng: `onRowClick`; hành động phụ ở `actions` (nút ⋮). */
export function DataTable<T>({ columns, rows, rowKey, onRowClick, actions }: {
  columns: Column<T>[]; rows: T[]; rowKey: (row: T) => string; onRowClick?: (row: T) => void; actions?: (row: T) => ReactNode
}) {
  return (
    <div className="dtable-wrap">
      <table className="dtable">
        <thead>
          <tr>{columns.map((c) => <th key={c.key}>{c.label}</th>)}{actions && <th aria-label="Hành động" />}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={rowKey(r)} className={onRowClick ? 'clickable' : ''} onClick={onRowClick ? () => onRowClick(r) : undefined}>
              {columns.map((c, i) => <td key={c.key} data-label={i === 0 ? undefined : c.label} className={`${i === 0 ? 'dt-main' : ''} ${c.className ?? ''}`}>{c.render(r)}</td>)}
              {actions && <td className="dt-actions" onClick={(e) => e.stopPropagation()}>{actions(r)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
