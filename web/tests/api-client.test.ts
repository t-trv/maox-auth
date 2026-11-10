import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, ApiError } from '@/lib/api-client'

const reply = (status: number, body?: unknown) => vi.fn().mockResolvedValue(new Response(body === undefined ? null : JSON.stringify(body), { status }))

afterEach(() => vi.unstubAllGlobals())

describe('api', () => {
  it('gọi qua /api và trả JSON', async () => {
    const f = reply(200, { code: 'a' })
    vi.stubGlobal('fetch', f)
    expect(await api('GET', '/apps/a')).toEqual({ code: 'a' })
    expect(f).toHaveBeenCalledWith('/api/apps/a', expect.objectContaining({ method: 'GET' }))
  })

  it('204 trả undefined', async () => {
    vi.stubGlobal('fetch', reply(204))
    expect(await api('DELETE', '/apps/a')).toBeUndefined()
  })

  it('lỗi API thành ApiError có mã và thông điệp', async () => {
    vi.stubGlobal('fetch', reply(409, { detail: { code: 'ROLE_MANAGED', message: 'Vai trò do manifest quản lý' } }))
    const err = await api('PUT', '/x', {}).catch((e: unknown) => e)
    expect(err).toBeInstanceOf(ApiError)
    expect(err).toMatchObject({ status: 409, code: 'ROLE_MANAGED', message: 'Vai trò do manifest quản lý' })
  })

  it('lỗi mạng thành ApiError NETWORK', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('fail')))
    await expect(api('GET', '/me')).rejects.toMatchObject({ status: 0, code: 'NETWORK' })
  })
})
