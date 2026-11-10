import type { NextRequest } from 'next/server'
import { proxy } from '@/lib/server'

type Ctx = { params: Promise<{ path: string[] }> }
const handle = async (req: NextRequest, { params }: Ctx) => proxy(req, (await params).path)

export { handle as GET, handle as POST, handle as PUT, handle as PATCH, handle as DELETE }
