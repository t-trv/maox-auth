import { describe, expect, it } from 'vitest'
import { createAppSchema } from '@/features/apps/schemas'
import { signupSchema } from '@/features/auth/schemas'
import { policySchema, typeSchema } from '@/features/rbac/schemas'
import { parseForm } from '@/lib/utils'

describe('schemas', () => {
  it('mã app phải đúng định dạng', () => {
    expect(() => parseForm(createAppSchema, { code: 'Bad Code', name: 'x' })).toThrow(/Mã app/)
    expect(parseForm(createAppSchema, { code: 'my_app', name: ' App ' })).toEqual({ code: 'my_app', name: 'App' })
  })

  it('đăng ký: mật khẩu tối thiểu 8 ký tự', () => {
    const base = { email: 'a@x.vn', name: '', org: 'Org' }
    expect(() => parseForm(signupSchema, { ...base, password: '1234567' })).toThrow(/tối thiểu 8/)
    expect(parseForm(signupSchema, { ...base, password: '12345678' }).org).toBe('Org')
  })

  it('loại tài nguyên: chuỗi cha và thuộc tính thành payload API', () => {
    const out = parseForm(typeSchema, { code: 'bill', name: 'Hoá đơn', is_container: false, parents: 'space, folder', attrs: 'deadline:Hạn chót, status' })
    expect(out.allowed_parent_types).toEqual(['space', 'folder'])
    expect(out.attr_schema).toEqual([{ key: 'deadline', label: 'Hạn chót' }, { key: 'status', label: 'status' }])
    expect(parseForm(typeSchema, { code: 'a', name: 'A', is_container: true, parents: '', attrs: '' }).allowed_parent_types).toBeNull()
  })

  it('chính sách: giờ và IP gộp thành điều kiện all; thiếu một đầu giờ thì lỗi', () => {
    const v = { name: 'Ban đêm', effect: 'deny', role_code: '', from: '22:00', to: '06:00', ips: '10.0.0.0/8' }
    expect(parseForm(policySchema, v).condition?.all).toHaveLength(2)
    expect(parseForm(policySchema, { ...v, from: '', to: '', ips: '' }).condition).toBeNull()
    expect(() => parseForm(policySchema, { ...v, to: '' })).toThrow(/giờ/)
  })
})
