'use client'

import { useState } from 'react'
import { Empty, List, ListRow, queryGate } from '@/components/ui'
import { useEntities } from '../hooks/use-entities'
import type { TreeNode } from '../types'
import { AccessDrawer } from './access-drawer'

/** Duyệt sâu theo parent_id để ra thứ tự hiển thị kèm độ sâu. Nút mồ côi (cha không còn) coi như gốc. */
function flatten(nodes: TreeNode[]): { node: TreeNode; depth: number }[] {
  const ids = new Set(nodes.map((n) => n.id))
  const children = new Map<string | null, TreeNode[]>()
  for (const n of nodes) {
    const key = n.parent_id && ids.has(n.parent_id) ? n.parent_id : null
    children.set(key, [...(children.get(key) ?? []), n])
  }
  const out: { node: TreeNode; depth: number }[] = []
  const walk = (parent: string | null, depth: number) => {
    for (const node of children.get(parent) ?? []) { out.push({ node, depth }); walk(node.id, depth + 1) }
  }
  walk(null, 0)
  return out
}

export function TreeTab({ code }: { code: string }) {
  const entities = useEntities(code)
  const [open, setOpen] = useState<TreeNode | null>(null)
  const wait = queryGate(entities)
  if (wait || !entities.data) return wait
  if (entities.data.length === 0) return <Empty>Chưa có tài nguyên nào. App tạo nút gốc khi khởi động và nộp manifest.</Empty>
  return (
    <>
      <List>
        {flatten(entities.data).map(({ node, depth }) => (
          <ListRow key={node.id} depth={depth} title={node.name} sub={node.type} onClick={() => setOpen(node)} />
        ))}
      </List>
      {open && <AccessDrawer code={code} node={open} onClose={() => setOpen(null)} />}
    </>
  )
}
