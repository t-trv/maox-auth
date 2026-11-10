/** Khoá cache TanStack Query. Dữ liệu của một app đều nằm dưới ['apps', code, …] nên một lệnh invalidate là làm mới cả app. */
export const qk = {
  me: ['me'] as const,
  apps: ['apps'] as const,
  app: (code: string) => ['apps', code] as const,
  appData: (code: string, kind: string) => ['apps', code, kind] as const,
}
