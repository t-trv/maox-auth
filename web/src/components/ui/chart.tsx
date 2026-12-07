'use client'

import Link from 'next/link'
import { useState } from 'react'

/** Mốc trên trục: số tròn ≥ giá trị lớn nhất (1, 2, 5 × 10ⁿ), tối thiểu 1 để cột không chạm trần khi toàn số 0. */
export function niceMax(n: number): number {
  if (n <= 1) return 1
  const p = 10 ** Math.floor(Math.log10(n))
  return ([1, 2, 5, 10].find((m) => m * p >= n) ?? 10) * p
}

export type ColumnPoint = { key: string; label: string; value: number }

/**
 * Đồ thị cột một chuỗi số liệu (vd theo ngày). Rê chuột vào cột hiện nhãn + giá trị;
 * mọi giá trị cũng có trong bảng ở mục "Xem dạng bảng" (cho bàn phím, trình đọc màn hình).
 */
export function ColumnChart({ title, sub, points, unit }: { title: string; sub?: string; points: ColumnPoint[]; unit: string }) {
  const [on, setOn] = useState<number | null>(null)
  const max = niceMax(Math.max(0, ...points.map((p) => p.value)))
  const tip = on === null ? null : points[on]
  return (
    <section className="chart-card">
      <h2>{title}{sub && <small>{sub}</small>}</h2>
      <div className="cols">
        <div className="cols-y" aria-hidden><span>{max}</span><span>{Number.isInteger(max / 2) ? max / 2 : ''}</span><span>0</span></div>
        <div className="cols-plot" role="img" aria-label={`${title}: ${sub ?? ''}`} onPointerLeave={() => setOn(null)}>
          {points.map((p, i) => (
            <span key={p.key} className={`col ${p.value === 0 ? 'zero' : ''} ${on === i ? 'on' : ''}`} onPointerEnter={() => setOn(i)}>
              <i style={{ height: `${(p.value / max) * 100}%` }} />
            </span>
          ))}
          {tip && on !== null && (
            <span className="chart-tip" style={{ left: `${((on + 0.5) / points.length) * 100}%` }}>
              <b>{tip.value}</b>{unit} · {tip.label}
            </span>
          )}
        </div>
        <div className="cols-x" aria-hidden><span>{points[0]?.label}</span><span>{points.at(-1)?.label}</span></div>
      </div>
      <details>
        <summary>Xem dạng bảng</summary>
        <table>
          <thead><tr><th scope="col">Ngày</th><th scope="col">{unit}</th></tr></thead>
          <tbody>{points.map((p) => <tr key={p.key}><td>{p.label}</td><td>{p.value}</td></tr>)}</tbody>
        </table>
      </details>
    </section>
  )
}

export type BarRow = { key: string; label: string; value: number; href?: string }

/** Thanh ngang một chuỗi số liệu, giá trị ở đầu thanh; dòng có `href` bấm được. */
export function BarList({ title, sub, rows }: { title: string; sub?: string; rows: BarRow[] }) {
  const max = Math.max(1, ...rows.map((r) => r.value))
  return (
    <section className="chart-card">
      <h2>{title}{sub && <small>{sub}</small>}</h2>
      <div className="hbars">
        {rows.map((r) => {
          const body = (
            <>
              <span className="hbar-name" title={r.label}>{r.label}</span>
              <span className="hbar-track"><i style={{ width: `${(r.value / max) * 100}%` }} /><b>{r.value}</b></span>
            </>
          )
          return r.href
            ? <Link key={r.key} href={r.href} className="hbar">{body}</Link>
            : <div key={r.key} className="hbar">{body}</div>
        })}
      </div>
    </section>
  )
}
