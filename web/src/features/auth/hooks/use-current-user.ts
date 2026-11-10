'use client'

import { useQuery } from '@tanstack/react-query'
import { qk } from '@/lib'
import { getMe } from '../api'

/** Người đang đăng nhập (dùng chung cache, nhiều nơi gọi vẫn một lần fetch). */
export const useCurrentUser = () => useQuery({ queryKey: qk.me, queryFn: getMe, staleTime: 5 * 60_000 })
