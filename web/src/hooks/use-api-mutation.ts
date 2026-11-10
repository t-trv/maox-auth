'use client'

import { useMutation, useQueryClient, type QueryKey } from '@tanstack/react-query'

/** Mutation gọi API; xong thì làm mới các khoá cache chỉ định (mặc định không làm mới gì). */
export function useApiMutation<V = void, R = unknown>(fn: (v: V) => Promise<R>, invalidate: QueryKey[] = []) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: fn,
    onSuccess: () => Promise.all(invalidate.map((queryKey) => qc.invalidateQueries({ queryKey }))),
  })
}
