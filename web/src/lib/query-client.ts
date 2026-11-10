import { QueryClient } from '@tanstack/react-query'
import { ApiError } from './api-client'

const STALE_MS = 15_000

export function makeQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: STALE_MS,
        refetchOnWindowFocus: false,
        // lỗi 4xx là lỗi của yêu cầu, thử lại cũng vô ích
        retry: (n, e) => !(e instanceof ApiError && e.status >= 400 && e.status < 500) && n < 2,
      },
    },
  })
}
