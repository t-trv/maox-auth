import { describe, expect, it } from 'vitest'
import { displayName, formatDateTime, initials } from '@/lib/utils'

describe('utils', () => {
  it('initials lấy hai chữ cuối', () => expect(initials('Nguyễn Văn An')).toBe('VA'))
  it('displayName ưu tiên tên, rồi phần đầu email', () => {
    expect(displayName({ name: 'An', email: 'a@x.vn' })).toBe('An')
    expect(displayName({ name: '', email: 'binh@x.vn' })).toBe('binh')
  })
  it('giờ luôn theo múi giờ Việt Nam', () => expect(formatDateTime('2026-01-01T17:30:00Z')).toContain('00:30'))
})
