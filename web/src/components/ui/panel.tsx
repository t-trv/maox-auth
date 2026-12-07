import type { ReactNode } from 'react'

/** Một block trong tab: tiêu đề nhỏ rồi nội dung. */
export const PanelSection = ({ title, children }: { title: string; children: ReactNode }) => (
  <section className="stack"><h2 className="group-label">{title}</h2>{children}</section>
)
