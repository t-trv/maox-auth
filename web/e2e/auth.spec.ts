import { expect, test, type Page } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { API_LOG } from '../playwright.config'

const PASSWORD = 'password123'
/** Ô báo lỗi của form (ErrorText); không dùng getByRole('alert') vì Next có sẵn một vùng alert báo chuyển trang. */
const formError = (page: Page) => page.locator('p.error-text')

/** Mã OTP mới nhất gửi tới email: API chưa cấu hình mail nên ghi nội dung mail ra log. */
async function otpFor(email: string, after = ''): Promise<string> {
  let code = ''
  await expect.poll(() => {
    const lines = readFileSync(API_LOG, 'utf8').split('\n').filter((l) => l.includes(`tới ${email}:`))
    code = lines.at(-1)?.match(/Mã của bạn: (\d{6})/)?.[1] ?? ''
    return code !== '' && code !== after
  }, { message: `chờ mã OTP gửi tới ${email}` }).toBe(true)
  return code
}

async function signup(page: Page, email: string) {
  await page.goto('/signup')
  await page.getByLabel('Họ và tên').fill('Người Thử E2E')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Tên tổ chức').fill('Tổ chức E2E')
  await page.getByLabel(/^Mật khẩu \(/).fill(PASSWORD)
  await page.getByLabel('Nhập lại mật khẩu').fill(PASSWORD)
  await page.getByRole('button', { name: 'Đăng ký' }).click()
  await expect(page.getByRole('heading', { name: 'Xác minh email' })).toBeVisible()
  await page.getByLabel('Mã xác minh').fill(await otpFor(email))
  await page.getByRole('button', { name: 'Xác minh' }).click()
  await expect(page).toHaveURL(/\/login$/)
}

async function login(page: Page, email: string, password: string) {
  await page.goto('/login')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Mật khẩu', { exact: true }).fill(password)
  await page.getByRole('button', { name: 'Đăng nhập' }).click()
}

const newEmail = () => `e2e${Date.now()}${Math.floor(Math.random() * 1000)}@thu.vn`

test('đăng ký, xác minh email rồi đăng nhập', async ({ page, context }) => {
  const email = newEmail()
  await signup(page, email)

  await login(page, email, 'sai-mat-khau')
  await expect(formError(page)).toBeVisible()
  await expect(page).toHaveURL(/\/login$/)

  await login(page, email, PASSWORD)
  await expect(page).toHaveURL(/\/apps$/)
  const cookies = (await context.cookies()).filter((c) => c.name.startsWith('maox_core_'))
  expect(cookies.map((c) => c.name).sort()).toEqual(['maox_core_at', 'maox_core_rt'])
  expect(cookies.every((c) => c.httpOnly)).toBe(true) // token không lộ ra JavaScript
})

test('chưa đăng nhập thì bị đưa về trang đăng nhập', async ({ page }) => {
  await page.goto('/apps')
  await expect(page).toHaveURL(/\/login/)
})

test('đăng nhập khi chưa xác minh email thì chuyển sang bước nhập mã', async ({ page }) => {
  const email = newEmail()
  await page.goto('/signup')
  await page.getByLabel('Họ và tên').fill('Chưa Xác Minh')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Tên tổ chức').fill('Tổ chức E2E')
  await page.getByLabel(/^Mật khẩu \(/).fill(PASSWORD)
  await page.getByLabel('Nhập lại mật khẩu').fill(PASSWORD)
  await page.getByRole('button', { name: 'Đăng ký' }).click()
  await expect(page.getByRole('heading', { name: 'Xác minh email' })).toBeVisible()

  await login(page, email, PASSWORD)
  await expect(page.getByRole('heading', { name: 'Xác minh email' })).toBeVisible()
})

test('quên mật khẩu: mã sai ở lại, mã đúng đặt được mật khẩu mới', async ({ page }) => {
  const email = newEmail()
  await signup(page, email)
  const signupCode = await otpFor(email)

  await page.goto('/login')
  await page.getByRole('link', { name: 'Quên mật khẩu?' }).click()
  await expect(page.getByRole('heading', { name: 'Quên mật khẩu' })).toBeVisible()
  await page.getByLabel('Email').fill(email)
  await page.getByRole('button', { name: 'Gửi mã' }).click()
  await expect(page.getByRole('heading', { name: 'Nhập mã xác nhận' })).toBeVisible()
  const code = await otpFor(email, signupCode)

  await page.getByLabel('Mã xác nhận').fill(code === '000000' ? '111111' : '000000')
  await page.getByRole('button', { name: 'Tiếp tục' }).click()
  await expect(formError(page)).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Nhập mã xác nhận' })).toBeVisible()

  await page.getByLabel('Mã xác nhận').fill(code)
  await page.getByRole('button', { name: 'Tiếp tục' }).click()
  await expect(page.getByRole('heading', { name: 'Đặt mật khẩu mới' })).toBeVisible()
  await page.getByLabel(/^Mật khẩu mới/).fill('matkhaumoi123')
  await page.getByLabel('Nhập lại mật khẩu mới').fill('matkhaumoi123')
  await page.getByRole('button', { name: 'Đặt lại mật khẩu' }).click()
  await expect(page).toHaveURL(/\/login$/)

  await login(page, email, PASSWORD)
  await expect(formError(page)).toBeVisible()
  await login(page, email, 'matkhaumoi123')
  await expect(page).toHaveURL(/\/apps$/)
})
